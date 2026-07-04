import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { Service } from './types'

export function useServices(filters: { vendor_id?: number } = {}) {
  return useQuery({
    queryKey: ['services', filters],
    queryFn: () => api.get<Service[]>(`/services${toQuery(filters)}`),
  })
}

export function useCreateService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<Service>) => api.post<Service>('/services', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['services'] }),
  })
}

export function useUpdateService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<Service> | { vendor_ids: number[] } }) =>
      api.put<Service>(`/services/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['services'] }),
  })
}

export function useDeleteService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/services/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['services'] }),
  })
}
