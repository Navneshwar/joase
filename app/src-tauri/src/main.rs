#![windows_subsystem = "windows"]

use std::io::{BufRead, BufReader};
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use tauri::{AppHandle, Manager, RunEvent, State};

#[derive(Clone, serde::Serialize)]
struct Address { port: u16, token: String }

#[derive(Default)]
struct Backend(Mutex<Option<(Child, Address)>>);

/// The Python runtime, the backend and the lessons: the repository in development, the installed files otherwise.
fn places(app: &AppHandle) -> Result<(PathBuf, PathBuf, PathBuf), String> {
    if cfg!(debug_assertions) {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../..");
        return Ok((root.join("backend/.venv/Scripts/python.exe"), root.join("backend"), root.join("content")));
    }
    let root = app.path().resource_dir().map_err(|e| e.to_string())?;
    Ok((root.join("python/python.exe"), root.join("backend"), root.join("content")))
}

fn start(app: &AppHandle) -> Result<(Child, Address), String> {
    let (python, code, content) = places(app)?;
    let data = app.path().app_data_dir().map_err(|e| e.to_string())?;
    let mut bytes = [0u8; 32];
    getrandom::fill(&mut bytes).map_err(|e| e.to_string())?;
    let token: String = bytes.iter().map(|b| format!("{b:02x}")).collect();

    let mut command = Command::new(python);
    command.args(["-m", "joase_api", "--port", "0", "--data"]).arg(data).arg("--content").arg(content)
        .current_dir(code).env("JOASE_TOKEN", &token).env("PYTHONUTF8", "1").env("PYTHONDONTWRITEBYTECODE", "1")
        .stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null());
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        command.creation_flags(0x0800_0000); // no console window
    }
    let mut child = command.spawn().map_err(|e| format!("The Python engine could not start: {e}"))?;
    let mut lines = BufReader::new(child.stdout.take().expect("stdout is piped")).lines();
    let (tell, hear) = std::sync::mpsc::channel();
    std::thread::spawn(move || {
        if let Some(port) = lines.by_ref().map_while(Result::ok).find_map(|l| l.strip_prefix("JOASE_READY ")?.trim().parse::<u16>().ok()) {
            let _ = tell.send(port);
        }
        // Keep reading, so the backend can never block on a full pipe.
        lines.for_each(drop);
    });
    match hear.recv_timeout(std::time::Duration::from_secs(30)).ok() {
        Some(port) => Ok((child, Address { port, token })),
        None => { let _ = child.kill(); let _ = child.wait(); Err("The Python engine stopped while starting.".into()) }
    }
}

#[tauri::command(async)]
fn backend(app: AppHandle, state: State<Backend>) -> Result<Address, String> {
    let mut running = state.0.lock().unwrap();
    if running.is_none() { *running = Some(start(&app)?); }
    Ok(running.as_ref().unwrap().1.clone())
}

/// Opens an https page in the learner's own browser.
#[tauri::command]
fn open_link(url: String) -> Result<(), String> {
    let safe = url.starts_with("https://") && url.chars().all(|c| c.is_ascii_graphic() && !"\"<>^`{|}\\".contains(c));
    if !safe { return Err("That link cannot be opened.".into()); }
    Command::new("rundll32").args(["url.dll,FileProtocolHandler", &url]).spawn().map(|_| ()).map_err(|e| e.to_string())
}

fn main() {
    tauri::Builder::default()
        .manage(Backend::default())
        .invoke_handler(tauri::generate_handler![backend, open_link])
        .build(tauri::generate_context!())
        .expect("JOASE could not open its window")
        .run(|app, event| {
            if let RunEvent::Exit = event {
                if let Some((mut child, _)) = app.state::<Backend>().0.lock().unwrap().take() {
                    drop(child.stdin.take()); // the backend exits when its input closes
                    for _ in 0..20 {
                        if matches!(child.try_wait(), Ok(Some(_))) { return; }
                        std::thread::sleep(std::time::Duration::from_millis(100));
                    }
                    let _ = child.kill();
                }
            }
        });
}
