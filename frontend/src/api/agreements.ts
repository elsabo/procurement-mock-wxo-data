import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { Agreement } from './types'

export function useAgreements(filters: { status?: string } = {}) {
  return useQuery({
    queryKey: ['agreements', filters],
    queryFn: () => api.get<Agreement[]>(`/agreements${toQuery(filters)}`),
  })
}

export function useCreateAgreement() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<Agreement>) => api.post<Agreement>('/agreements', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}

export function useUpdateAgreement() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<Agreement> }) => api.put<Agreement>(`/agreements/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}

export function useDeleteAgreement() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/agreements/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}

export function useAddAgreementMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, material_id }: { id: number; material_id: number }) =>
      api.post<Agreement>(`/agreements/${id}/materials`, { material_id }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}

export function useRemoveAgreementMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, materialId }: { id: number; materialId: number }) => api.delete<Agreement>(`/agreements/${id}/materials/${materialId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}

export function useAddAgreementService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, service_id }: { id: number; service_id: number }) => api.post<Agreement>(`/agreements/${id}/services`, { service_id }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}

export function useRemoveAgreementService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, serviceId }: { id: number; serviceId: number }) => api.delete<Agreement>(`/agreements/${id}/services/${serviceId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['agreements'] }),
  })
}
