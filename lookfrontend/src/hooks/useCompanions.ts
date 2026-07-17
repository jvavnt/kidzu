import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { ChildCompanion, CompanionCatalogItem, CompanionType } from '../types/api'

const COMPANIONS_KEY = ['companions']

export function useCompanionCatalog() {
  return useQuery({
    queryKey: COMPANIONS_KEY,
    queryFn: async () => (await apiClient.get<CompanionCatalogItem[]>('/companions')).data,
  })
}

export function useCurrentCompanion(childId: string | undefined) {
  return useQuery({
    queryKey: [...COMPANIONS_KEY, 'current', childId],
    queryFn: async () =>
      (await apiClient.get<ChildCompanion>('/companions/current', { params: { child_id: childId } })).data,
    enabled: !!childId,
    retry: false,
  })
}

export function useSelectCompanion() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (input: { childId: string; companionType: CompanionType; nickname?: string | null }) =>
      (
        await apiClient.post<ChildCompanion>('/companions/select', {
          child_id: input.childId,
          companion_type: input.companionType,
          nickname: input.nickname ?? null,
        })
      ).data,
    onSuccess: (_data, variables) =>
      queryClient.invalidateQueries({ queryKey: [...COMPANIONS_KEY, 'current', variables.childId] }),
  })
}
