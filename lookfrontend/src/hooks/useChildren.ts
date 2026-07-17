import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { Child } from '../types/api'

const CHILDREN_KEY = ['children']

export function useChildren() {
  return useQuery({
    queryKey: CHILDREN_KEY,
    queryFn: async () => (await apiClient.get<Child[]>('/children')).data,
  })
}

export function useChild(childId: string | undefined) {
  return useQuery({
    queryKey: [...CHILDREN_KEY, childId],
    queryFn: async () => (await apiClient.get<Child>(`/children/${childId}`)).data,
    enabled: !!childId,
  })
}

export interface ChildInput {
  name: string
  date_of_birth: string
  avatar_url?: string | null
}

export function useCreateChild() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (input: ChildInput) => (await apiClient.post<Child>('/children', input)).data,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: CHILDREN_KEY }),
  })
}

export function useUpdateChild(childId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (input: Partial<ChildInput>) =>
      (await apiClient.patch<Child>(`/children/${childId}`, input)).data,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: CHILDREN_KEY }),
  })
}

export function useDeleteChild() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (childId: string) => {
      await apiClient.delete(`/children/${childId}`)
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: CHILDREN_KEY }),
  })
}
