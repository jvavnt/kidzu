import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react'
import { apiClient, setAccessToken, setOnAuthFailure } from '../apiClient'
import type { AccessTokenResponse, Parent } from '../../types/api'

interface AuthContextValue {
  parent: Parent | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName: string) => Promise<void>
  logout: () => Promise<void>
  refreshParent: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

async function fetchMe(): Promise<Parent> {
  const res = await apiClient.get<Parent>('/parents/me')
  return res.data
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [parent, setParent] = useState<Parent | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const clearSession = useCallback(() => {
    setAccessToken(null)
    setParent(null)
  }, [])

  useEffect(() => {
    setOnAuthFailure(() => clearSession())
  }, [clearSession])

  const hasAttemptedRefresh = useRef(false)
  // Set the moment an explicit login/register succeeds, so the initial
  // silent-refresh attempt (which can still be in flight - e.g. a fast
  // register-then-navigate in the same tick) never clobbers a session
  // that a real login already established by the time it resolves.
  const authEstablishedRef = useRef(false)

  useEffect(() => {
    // Refresh tokens rotate on use, so React StrictMode's double-invoke of
    // this effect must not fire two concurrent /auth/refresh calls - the
    // second would revoke the cookie the first just issued and log the
    // user back out. Guard so it only ever runs once per mount.
    if (hasAttemptedRefresh.current) return
    hasAttemptedRefresh.current = true

    // No "cancelled on unmount" guard here: AuthProvider lives at the app
    // root and only "unmounts" via React StrictMode's dev-only simulated
    // mount->unmount->remount, which must not discard this attempt's own
    // (only) in-flight result.
    async function trySilentRefresh() {
      try {
        const res = await apiClient.post<AccessTokenResponse>('/auth/refresh')
        setAccessToken(res.data.access_token)
        const me = await fetchMe()
        if (!authEstablishedRef.current) setParent(me)
      } catch {
        if (!authEstablishedRef.current) clearSession()
      } finally {
        setIsLoading(false)
      }
    }
    trySilentRefresh()
  }, [clearSession])

  const login = useCallback(async (email: string, password: string) => {
    const res = await apiClient.post<AccessTokenResponse>('/auth/login', { email, password })
    setAccessToken(res.data.access_token)
    const me = await fetchMe()
    authEstablishedRef.current = true
    setParent(me)
    setIsLoading(false)
  }, [])

  const register = useCallback(async (email: string, password: string, fullName: string) => {
    await apiClient.post('/auth/register', { email, password, full_name: fullName })
    await login(email, password)
  }, [login])

  const logout = useCallback(async () => {
    try {
      await apiClient.post('/auth/logout')
    } finally {
      clearSession()
    }
  }, [clearSession])

  const refreshParent = useCallback(async () => {
    const me = await fetchMe()
    setParent(me)
  }, [])

  const value = useMemo(
    () => ({
      parent,
      isLoading,
      isAuthenticated: parent !== null,
      login,
      register,
      logout,
      refreshParent,
    }),
    [parent, isLoading, login, register, logout, refreshParent],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider')
  return ctx
}
