import { invoke, isTauri } from '@tauri-apps/api/core'

/** Opens a page in the normal browser. JOASE itself never loads it. */
export async function openLink(url: string) {
  if (!url.startsWith('https://')) throw new Error('That link cannot be opened.')
  if (isTauri()) await invoke('open_link', { url })
  else window.open(url, '_blank', 'noopener')
}
