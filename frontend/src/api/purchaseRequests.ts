import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { PurchaseOrder, PurchaseRequest } from './types'

export function usePurchaseRequests(filters: { status?: string; request_type?: string } = {}) {
  return useQuery({
    queryKey: ['purchase-requests', filters],
    queryFn: () => api.get<PurchaseRequest[]>(`/purchase-requests${toQuery(filters)}`),
  })
}

export function useCreatePurchaseRequest() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<PurchaseRequest>) => api.post<PurchaseRequest>('/purchase-requests', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useUpdatePurchaseRequest() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<PurchaseRequest> }) =>
      api.put<PurchaseRequest>(`/purchase-requests/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useDeletePurchaseRequest() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/purchase-requests/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useAddPurchaseRequestVendor() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, vendor_id }: { id: number; vendor_id: number }) =>
      api.post<PurchaseRequest>(`/purchase-requests/${id}/vendors`, { vendor_id }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useUpdatePurchaseRequestVendorQuote() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      id,
      vendorId,
      data,
    }: {
      id: number
      vendorId: number
      data: { quote_status?: string; quoted_amount?: number | null; quote_date?: string | null; quote_notes?: string | null }
    }) => api.put<PurchaseRequest>(`/purchase-requests/${id}/vendors/${vendorId}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useRemovePurchaseRequestVendor() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, vendorId }: { id: number; vendorId: number }) =>
      api.delete<PurchaseRequest>(`/purchase-requests/${id}/vendors/${vendorId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useAddPurchaseRequestMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      id,
      material_id,
      quantity,
      estimated_unit_cost,
    }: {
      id: number
      material_id: number
      quantity: number
      estimated_unit_cost?: number
    }) => api.post(`/purchase-requests/${id}/materials`, { material_id, quantity, estimated_unit_cost }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useRemovePurchaseRequestMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, materialId }: { id: number; materialId: number }) =>
      api.delete<PurchaseRequest>(`/purchase-requests/${id}/materials/${materialId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useAddPurchaseRequestService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, service_id, estimated_cost }: { id: number; service_id: number; estimated_cost?: number }) =>
      api.post(`/purchase-requests/${id}/services`, { service_id, estimated_cost }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useRemovePurchaseRequestService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, serviceId }: { id: number; serviceId: number }) =>
      api.delete<PurchaseRequest>(`/purchase-requests/${id}/services/${serviceId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useApprovePurchaseRequest() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, approved_by_id }: { id: number; approved_by_id: number }) =>
      api.post<PurchaseRequest>(`/purchase-requests/${id}/approve`, { approved_by_id }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-requests'] }),
  })
}

export function useConvertPurchaseRequestToPO() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id }: { id: number }) =>
      api.post<{ purchase_request: PurchaseRequest; purchase_order: PurchaseOrder }>(`/purchase-requests/${id}/convert-to-po`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['purchase-requests'] })
      queryClient.invalidateQueries({ queryKey: ['purchase-orders'] })
    },
  })
}
