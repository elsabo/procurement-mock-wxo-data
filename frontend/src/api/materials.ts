import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { Material } from './types'

export function useMaterials(filters: { vendor_id?: number } = {}) {
  return useQuery({
    queryKey: ['materials', filters],
    queryFn: () => api.get<Material[]>(`/materials${toQuery(filters)}`),
  })
}

export function useCreateMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<Material>) => api.post<Material>('/materials', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['materials'] }),
  })
}

export function useUpdateMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<Material> }) => api.put<Material>(`/materials/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['materials'] }),
  })
}

export function useDeleteMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/materials/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['materials'] }),
  })
}
