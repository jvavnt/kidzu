import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { Story, StoryListItem } from '../types/api'

const STORY_KEY = ['story']

export function useStoryHistory(childId: string | undefined) {
  return useQuery({
    queryKey: [...STORY_KEY, 'history', childId],
    queryFn: async () =>
      (await apiClient.get<StoryListItem[]>('/story/history', { params: { child_id: childId } })).data,
    enabled: !!childId,
  })
}

export function useStoryDetail(storyId: string | undefined) {
  return useQuery({
    queryKey: [...STORY_KEY, 'detail', storyId],
    queryFn: async () => (await apiClient.get<Story>(`/story/${storyId}`)).data,
    enabled: !!storyId,
  })
}

export function useGenerateStory() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (homeworkId: string) =>
      (await apiClient.post<Story>('/story/generate', { homework_id: homeworkId })).data,
    onSuccess: (story) => {
      queryClient.invalidateQueries({ queryKey: [...STORY_KEY, 'history', story.child_id] })
    },
  })
}
