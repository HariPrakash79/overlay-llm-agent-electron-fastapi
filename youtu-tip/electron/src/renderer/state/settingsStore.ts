import { create } from 'zustand'
import type { AppSettings } from '@shared/types'
import { rendererLogger } from '../utils/logger'

interface SettingsState {
  data: AppSettings | null
  loading: boolean
  error: string | null
  fetchSettings: () => Promise<void>
  updateSettings: (payload: Partial<AppSettings>) => Promise<boolean>
}

export const useSettingsStore = create<SettingsState>((set, get) => ({
  data: null,
  loading: false,
  error: null,
  async fetchSettings() {
    try {
      set({ loading: true, error: null })
      const result = await window.tipSettings?.get?.()
      if (result) {
        set({ data: result, loading: false, error: null })
      } else {
        set({ loading: false, error: 'Unable to fetch settings' })
      }
    } catch (error) {
      rendererLogger.error('fetch settings failed', { error: (error as Error)?.message })
      set({ loading: false, error: 'Failed to load settings' })
    }
  },
  async updateSettings(payload) {
    try {
      set({ loading: true, error: null })
      const result = await window.tipSettings?.update?.(payload)
      if (result) {
        set({ data: result, loading: false, error: null })
        return true
      }
    } catch (error) {
      rendererLogger.error('update settings failed', { error: (error as Error)?.message })
      set({ loading: false, error: 'Failed to save settings' })
      return false
    }
    set({ loading: false, error: 'Failed to save settings' })
    return false
  },
}))
