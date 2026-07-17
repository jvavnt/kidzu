import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { AdminParentListResponse, AdminStats } from '../types/api'

export function useAdminParents(page: number) {
  return useQuery({
    queryKey: ['admin', 'parents', page],
    queryFn: async () =>
      (await apiClient.get<AdminParentListResponse>('/admin/parents', { params: { page } })).data,
  })
}

export function useAdminStats() {
  return useQuery({
    queryKey: ['admin', 'stats'],
    queryFn: async () => (await apiClient.get<AdminStats>('/admin/stats')).data,
  })
}

export function useSetParentActive() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async ({ parentId, isActive }: { parentId: string; isActive: boolean }) =>
      (
        await apiClient.patch(`/admin/parents/${parentId}/active`, { is_active: isActive })
      ).data,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['admin', 'parents'] }),
  })
}
