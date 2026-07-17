import { useQuery } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { LearningReport } from '../types/api'

export function useLearningReport(childId: string | undefined) {
  return useQuery({
    queryKey: ['learning', 'report', childId],
    queryFn: async () => (await apiClient.get<LearningReport>(`/learning/report/${childId}`)).data,
    enabled: !!childId,
  })
}
