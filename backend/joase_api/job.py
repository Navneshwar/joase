"""Windows accident protection, not a sandbox. Learner code has the user's rights."""
import ctypes as c
from ctypes import wintypes as w

kernel = c.WinDLL("kernel32", use_last_error=True)
ntdll = c.WinDLL("ntdll")
SIZE = c.c_size_t


class Basic(c.Structure):
    _fields_ = [("process_time", c.c_int64), ("job_time", c.c_int64),
                ("flags", w.DWORD), ("min_ws", SIZE), ("max_ws", SIZE),
                ("processes", w.DWORD), ("affinity", SIZE),
                ("priority", w.DWORD), ("scheduling", w.DWORD)]


class Extended(c.Structure):
    _fields_ = [("basic", Basic), ("io", c.c_uint64 * 6),
                ("process_memory", SIZE), ("job_memory", SIZE),
                ("peak_process", SIZE), ("peak_job", SIZE)]


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.argtypes, fn.restype = args, result
    return fn


create = bind(kernel, "CreateJobObjectW", w.HANDLE, w.LPVOID, w.LPCWSTR)
configure = bind(kernel, "SetInformationJobObject", w.BOOL, w.HANDLE, c.c_int, w.LPVOID, w.DWORD)
assign = bind(kernel, "AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)
close = bind(kernel, "CloseHandle", w.BOOL, w.HANDLE)
resume = bind(ntdll, "NtResumeProcess", c.c_long, w.HANDLE)


def attach(process, memory=512 * 1024**2):
    handle = create(None, None)
    if not handle:
        raise c.WinError(c.get_last_error())
    limits = Extended()
    limits.basic.flags = 0x2000 | (0x200 if memory else 0)  # KILL_ON_JOB_CLOSE and JOB_MEMORY
    limits.job_memory = memory or 0
    try:
        if not configure(handle, 9, c.byref(limits), c.sizeof(limits)):
            raise c.WinError(c.get_last_error())
        if not assign(handle, int(process._handle)):
            raise c.WinError(c.get_last_error())
        if resume(int(process._handle)) != 0:
            raise OSError("Could not resume the learner process.")
        return handle
    except BaseException:
        close(handle)
        raise

