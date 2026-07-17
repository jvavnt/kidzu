import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { Mission, MissionCompleteResponse, MissionProgress } from '../types/api'

const MISSIONS_KEY = ['missions']

export function useMissionsForStory(storyId: string | undefined) {
  return useQuery({
    queryKey: [...MISSIONS_KEY, storyId],
    queryFn: async () => (await apiClient.get<Mission[]>('/missions', { params: { story_id: storyId } })).data,
    enabled: !!storyId,
  })
}

export function useStartMission() {
  return useMutation({
    mutationFn: async (input: { missionId: string; childId: string }) =>
      (
        await apiClient.post<MissionProgress>('/missions/start', {
          mission_id: input.missionId,
          child_id: input.childId,
        })
      ).data,
  })
}

export function useCompleteMission() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (input: { missionProgressId: string; childId: string; answerText: string }) =>
      (
        await apiClient.post<MissionCompleteResponse>('/missions/complete', {
          mission_progress_id: input.missionProgressId,
          child_id: input.childId,
          answer_text: input.answerText,
        })
      ).data,
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: ['gamification', 'profile', variables.childId] })
      queryClient.invalidateQueries({ queryKey: ['gamification', 'achievements', variables.childId] })
    },
  })
}
