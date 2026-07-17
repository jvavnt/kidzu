import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type {
  Homework,
  HomeworkAnalysis,
  HomeworkListItem,
  PracticeQuestion,
} from '../types/api'

const HOMEWORK_KEY = ['homework']

export function useHomeworkList(childId?: string) {
  return useQuery({
    queryKey: [...HOMEWORK_KEY, childId ?? 'all'],
    queryFn: async () =>
      (
        await apiClient.get<HomeworkListItem[]>('/homework', {
          params: childId ? { child_id: childId } : undefined,
        })
      ).data,
  })
}

export function useHomeworkDetail(homeworkId: string | undefined) {
  return useQuery({
    queryKey: [...HOMEWORK_KEY, 'detail', homeworkId],
    queryFn: async () => (await apiClient.get<Homework>(`/homework/${homeworkId}`)).data,
    enabled: !!homeworkId,
  })
}

export function useUploadHomework() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async ({ childId, files }: { childId: string; files: File[] }) => {
      const formData = new FormData()
      formData.append('child_id', childId)
      files.forEach((file) => formData.append('files', file))
      const res = await apiClient.post<Homework>('/homework/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return res.data
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: HOMEWORK_KEY }),
  })
}

export function useDeleteHomework() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (homeworkId: string) => {
      await apiClient.delete(`/homework/${homeworkId}`)
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: HOMEWORK_KEY }),
  })
}

export function useRunOcr() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (homeworkId: string) =>
      (await apiClient.post('/ocr/extract', { homework_id: homeworkId })).data,
    onSuccess: (_data, homeworkId) =>
      queryClient.invalidateQueries({ queryKey: [...HOMEWORK_KEY, 'detail', homeworkId] }),
  })
}

export function useAnalyzeHomework() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (homeworkId: string) =>
      (await apiClient.post<HomeworkAnalysis>('/ai/analyze-homework', { homework_id: homeworkId })).data,
    onSuccess: (_data, homeworkId) => {
      queryClient.invalidateQueries({ queryKey: [...HOMEWORK_KEY, 'detail', homeworkId] })
      queryClient.invalidateQueries({ queryKey: HOMEWORK_KEY })
    },
  })
}

export function useGeneratePractice() {
  return useMutation({
    mutationFn: async ({
      homeworkId,
      difficulty,
      count,
    }: {
      homeworkId: string
      difficulty: string
      count?: number
    }) =>
      (
        await apiClient.post<PracticeQuestion[]>('/ai/generate-practice', {
          homework_id: homeworkId,
          difficulty,
          count: count ?? 3,
        })
      ).data,
  })
}

export function useSubmitPracticeAttempt() {
  return useMutation({
    mutationFn: async ({
      questionId,
      childId,
      answerText,
    }: {
      questionId: string
      childId: string
      answerText: string
    }) =>
      (
        await apiClient.post(
          `/practice/${questionId}/attempt`,
          { answer_text: answerText },
          { params: { child_id: childId } },
        )
      ).data,
  })
}
