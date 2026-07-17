import { useQuery } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { Achievement, GamificationProfile } from '../types/api'

export function useGamificationProfile(childId: string | undefined) {
  return useQuery({
    queryKey: ['gamification', 'profile', childId],
    queryFn: async () =>
      (await apiClient.get<GamificationProfile>('/gamification/profile', { params: { child_id: childId } })).data,
    enabled: !!childId,
  })
}

export function useAchievements(childId: string | undefined) {
  return useQuery({
    queryKey: ['gamification', 'achievements', childId],
    queryFn: async () => (await apiClient.get<Achievement[]>('/achievements', { params: { child_id: childId } })).data,
    enabled: !!childId,
  })
}
