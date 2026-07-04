import { useMemo, useState } from 'react'
import {
  TableToolbarSearch,
  Dropdown,
  TextInput,
  TextArea,
  Select,
  SelectItem,
  NumberInput,
  Tag,
  Button,
  Table,
  TableHead,
  TableRow,
  TableHeader,
  TableBody,
  TableCell,
} from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import StatusTag from '../components/StatusTag'
import {
  usePurchaseRequests,
  useCreatePurchaseRequest,
  useUpdatePurchaseRequest,
  useDeletePurchaseRequest,
  useAddPurchaseRequestVendor,
  useUpdatePurchaseRequestVendorQuote,
  useRemovePurchaseRequestVendor,
  useAddPurchaseRequestMaterial,
  useRemovePurchaseRequestMaterial,
  useAddPurchaseRequestService,
  useRemovePurchaseRequestService,
  useApprovePurchaseRequest,
  useConvertPurchaseRequestToPO,
} from '../api/purchaseRequests'
import { useLocations } from '../api/locations'
import { useMaterials } from '../api/materials'
import { useServices } from '../api/services'
import { useVendors } from '../api/vendors'
import { useUsers } from '../api/users'
import type { PurchaseRequest } from '../api/types'

const HEADERS = [
  { key: 'type', header: 'Type' },
  { key: 'requestor', header: 'Requestor' },
  { key: 'justification', header: 'Justification' },
  { key: 'budget', header: 'Est. Budget' },
  { key: 'vendors', header: 'Vendors' },
  { key: 'status', header: 'Status' },
]

const STATUSES = ['Draft', 'Pending Quotes', 'Quotes Received', 'Approved', 'Rejected', 'Converted']
const STATUS_COLORS = { Approved: 'green', Converted: 'blue', Draft: 'purple', Rejected: 'red' } as const
const NEW_REQUEST: Partial<PurchaseRequest> = {
  request_type: 'Material',
  status: 'Draft',
  request_date: new Date().toISOString().slice(0, 10),
  total_estimated_cost: 0,
}

export default function PurchaseRequestsPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<PurchaseRequest | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<PurchaseRequest>>({})
  const [addVendorId, setAddVendorId] = useState<number | null>(null)
  const [addMaterialId, setAddMaterialId] = useState<number | null>(null)
  const [addQty, setAddQty] = useState(1)
  const [addUnitCost, setAddUnitCost] = useState(0)
  const [addServiceId, setAddServiceId] = useState<number | null>(null)
  const [addCost, setAddCost] = useState(0)
  const [approverId, setApproverId] = useState<number | null>(null)
  type QuoteDraft = { quote_status?: string; quoted_amount?: number | null; quote_date?: string; quote_notes?: string }
  const [quoteEdits, setQuoteEdits] = useState<Record<number, QuoteDraft>>({})

  const { data, isLoading, error } = usePurchaseRequests(statusFilter ? { status: statusFilter } : {})
  const { data: locations } = useLocations()
  const { data: materials } = useMaterials()
  const { data: services } = useServices()
  const { data: vendors } = useVendors()
  const { data: users } = useUsers()

  const createMutation = useCreatePurchaseRequest()
  const updateMutation = useUpdatePurchaseRequest()
  const deleteMutation = useDeletePurchaseRequest()
  const addVendorMutation = useAddPurchaseRequestVendor()
  const updateVendorQuoteMutation = useUpdatePurchaseRequestVendorQuote()
  const removeVendorMutation = useRemovePurchaseRequestVendor()
  const addMaterialMutation = useAddPurchaseRequestMaterial()
  const removeMaterialMutation = useRemovePurchaseRequestMaterial()
  const addServiceMutation = useAddPurchaseRequestService()
  const removeServiceMutation = useRemovePurchaseRequestService()
  const approveMutation = useApprovePurchaseRequest()
  const convertMutation = useConvertPurchaseRequestToPO()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((pr) => (pr.requestor_name ?? '').toLowerCase().includes(q) || (pr.justification ?? '').toLowerCase().includes(q))
  }, [data, search])

  function openModal(pr: PurchaseRequest) {
    setSelected(pr)
    setForm(pr)
    setAddVendorId(null)
    setAddMaterialId(null)
    setAddServiceId(null)
    setApproverId(null)
    setQuoteEdits({})
  }
  function openCreateModal() {
    setIsCreating(true)
    setForm(NEW_REQUEST)
  }
  function closeModal() {
    setSelected(null)
    setIsCreating(false)
    setForm({})
  }
  function refreshSelected(updated: PurchaseRequest) {
    setSelected(updated)
    setForm(updated)
  }
  function handleSave() {
    if (isCreating) {
      createMutation.mutate(form, { onSuccess: closeModal })
    } else if (selected) {
      updateMutation.mutate(
        {
          id: selected.purchase_request_id,
          data: {
            request_type: form.request_type,
            status: form.status,
            location_id: form.location_id,
            total_estimated_cost: form.total_estimated_cost,
            required_by_date: form.required_by_date ?? null,
            justification: form.justification,
          },
        },
        { onSuccess: closeModal },
      )
    }
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete purchase request #${selected.purchase_request_id}?`)) return
    deleteMutation.mutate(selected.purchase_request_id, { onSuccess: closeModal })
  }
  function handleApprove() {
    if (!selected || !approverId) return
    if (!confirm('Approve this request?')) return
    approveMutation.mutate({ id: selected.purchase_request_id, approved_by_id: approverId }, { onSuccess: refreshSelected })
  }
  function handleConvert() {
    if (!selected) return
    if (!confirm('Convert to Purchase Order?')) return
    convertMutation.mutate({ id: selected.purchase_request_id }, { onSuccess: (res) => refreshSelected(res.purchase_request) })
  }
  function handleAddVendor() {
    if (!selected || !addVendorId) return
    addVendorMutation.mutate({ id: selected.purchase_request_id, vendor_id: addVendorId }, { onSuccess: (updated) => { refreshSelected(updated); setAddVendorId(null) } })
  }
  function handleRemoveVendor(vendorId: number) {
    if (!selected) return
    removeVendorMutation.mutate({ id: selected.purchase_request_id, vendorId }, { onSuccess: refreshSelected })
  }
  function setQuoteDraft(vendorId: number, patch: QuoteDraft) {
    setQuoteEdits((prev) => ({ ...prev, [vendorId]: { ...prev[vendorId], ...patch } }))
  }
  function handleSaveQuote(vendorId: number) {
    if (!selected) return
    const draft = quoteEdits[vendorId]
    if (!draft) return
    updateVendorQuoteMutation.mutate(
      { id: selected.purchase_request_id, vendorId, data: draft },
      {
        onSuccess: (updated) => {
          refreshSelected(updated)
          setQuoteEdits((prev) => {
            const next = { ...prev }
            delete next[vendorId]
            return next
          })
        },
      },
    )
  }
  function handleAddMaterial() {
    if (!selected || !addMaterialId) return
    addMaterialMutation.mutate(
      { id: selected.purchase_request_id, material_id: addMaterialId, quantity: addQty, estimated_unit_cost: addUnitCost || undefined },
      {
        onSuccess: () => {
          setAddMaterialId(null)
          setAddQty(1)
          setAddUnitCost(0)
        },
      },
    )
  }
  function handleRemoveMaterial(materialId: number) {
    if (!selected) return
    removeMaterialMutation.mutate({ id: selected.purchase_request_id, materialId }, { onSuccess: refreshSelected })
  }
  function handleAddService() {
    if (!selected || !addServiceId) return
    addServiceMutation.mutate(
      { id: selected.purchase_request_id, service_id: addServiceId, estimated_cost: addCost || undefined },
      {
        onSuccess: () => {
          setAddServiceId(null)
          setAddCost(0)
        },
      },
    )
  }
  function handleRemoveService(serviceId: number) {
    if (!selected) return
    removeServiceMutation.mutate({ id: selected.purchase_request_id, serviceId }, { onSuccess: refreshSelected })
  }

  const currentVendorIds = (form.vendors ?? []).map((v) => v.vendor_id)
  const availableVendors = (vendors ?? []).filter((v) => !currentVendorIds.includes(v.vendor_id)).map((v) => ({ id: v.vendor_id, label: v.vendor_name }))

  const currentItems = form.items ?? []
  const materialIds = form.request_type === 'Material' ? currentItems.map((i) => i.material_id).filter((id): id is number => id !== undefined) : []
  const serviceIds = form.request_type === 'Service' ? currentItems.map((i) => i.service_id).filter((id): id is number => id !== undefined) : []
  const availableMaterials = (materials ?? [])
    .filter((m) => !materialIds.includes(m.material_id))
    .map((m) => ({ id: m.material_id, label: `${m.internal_code} — ${m.short_description}` }))
  const availableServices = (services ?? [])
    .filter((s) => !serviceIds.includes(s.service_id))
    .map((s) => ({ id: s.service_id, label: s.short_description }))

  const canApprove = selected && !['Approved', 'Converted', 'Rejected'].includes(selected.status)
  const canConvert = selected && selected.status === 'Approved' && !selected.converted_to_po_id
  const isModalOpen = !!selected || isCreating
  const canSave = !!form.requestor_id && !!form.location_id && !!form.request_type && !!form.request_date

  return (
    <>
      <DataTablePage
        title="Purchase Requests"
        headers={HEADERS}
        items={filtered}
        getId={(pr) => pr.purchase_request_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add purchase request"
        renderRow={(pr) => ({
          type: <Tag type="cool-gray">{pr.request_type}</Tag>,
          requestor: pr.requestor_name ?? '—',
          justification: (pr.justification ?? '').slice(0, 60) + ((pr.justification ?? '').length > 60 ? '…' : ''),
          budget: `$${Number(pr.total_estimated_cost).toFixed(2)}`,
          vendors: <Tag type="teal">{pr.vendors_count ?? pr.vendors.length}</Tag>,
          status: <StatusTag status={pr.status} colorMap={STATUS_COLORS} />,
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search requestor or justification…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="pr-status-filter"
              titleText=""
              label="All statuses"
              items={[null, ...STATUSES]}
              itemToString={(item) => item ?? 'All statuses'}
              selectedItem={statusFilter}
              onChange={(e: { selectedItem: string | null }) => setStatusFilter(e.selectedItem)}
            />
          </>
        }
      />

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Purchase Request' : `Purchase Request #${(selected as PurchaseRequest).purchase_request_id}`}
          label={form.request_type}
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          {!isCreating && selected && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
              <StatusTag status={selected.status} colorMap={STATUS_COLORS} />
              {selected.converted_to_po_id && <span>→ PO #{selected.converted_to_po_id}</span>}
              {canApprove && (
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'flex-end' }}>
                  <Select
                    id="pr-approver"
                    labelText="Approver"
                    value={approverId ?? ''}
                    onChange={(e) => setApproverId(e.target.value ? Number(e.target.value) : null)}
                  >
                    <SelectItem value="" text="Select approver…" />
                    {users?.map((u) => (
                      <SelectItem key={u.user_id} value={u.user_id} text={u.name} />
                    ))}
                  </Select>
                  <Button kind="tertiary" size="sm" disabled={!approverId || approveMutation.isPending} onClick={handleApprove}>
                    Approve
                  </Button>
                </div>
              )}
              {canConvert && (
                <Button kind="tertiary" size="sm" disabled={convertMutation.isPending} onClick={handleConvert}>
                  Convert to PO
                </Button>
              )}
            </div>
          )}

          <Select id="pr-type" labelText="Request type" value={form.request_type ?? ''} onChange={(e) => setForm({ ...form, request_type: e.target.value as 'Material' | 'Service' })}>
            <SelectItem value="Material" text="Material" />
            <SelectItem value="Service" text="Service" />
          </Select>
          <Select id="pr-status" labelText="Status" value={form.status ?? ''} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            {STATUSES.map((s) => (
              <SelectItem key={s} value={s} text={s} />
            ))}
          </Select>
          {isCreating ? (
            <>
              <Select
                id="pr-requestor-new"
                labelText="Requestor"
                value={form.requestor_id ?? ''}
                onChange={(e) => setForm({ ...form, requestor_id: Number(e.target.value) })}
              >
                <SelectItem value="" text="— Select requestor —" />
                {users?.map((u) => (
                  <SelectItem key={u.user_id} value={u.user_id} text={u.name} />
                ))}
              </Select>
              <TextInput
                id="pr-request-date-new"
                labelText="Request date"
                type="date"
                value={form.request_date ?? ''}
                onChange={(e) => setForm({ ...form, request_date: e.target.value })}
              />
            </>
          ) : (
            <>
              <TextInput id="pr-requestor" labelText="Requestor" value={selected?.requestor_name ?? '—'} readOnly />
              <TextInput id="pr-request-date" labelText="Request date" value={selected?.request_date ?? ''} readOnly />
              {selected?.approved_by_name && <TextInput id="pr-approved-by" labelText="Approved by" value={selected.approved_by_name} readOnly />}
            </>
          )}
          <Select
            id="pr-location"
            labelText="Location"
            value={form.location_id ?? ''}
            onChange={(e) => setForm({ ...form, location_id: Number(e.target.value) })}
          >
            <SelectItem value="" text="— Select location —" />
            {locations?.map((l) => (
              <SelectItem key={l.location_id} value={l.location_id} text={l.name} />
            ))}
          </Select>
          <NumberInput
            id="pr-budget"
            label="Estimated budget"
            value={Number(form.total_estimated_cost ?? 0)}
            onChange={(_e, { value }) => setForm({ ...form, total_estimated_cost: Number(value) })}
          />
          <TextInput
            id="pr-required-by"
            labelText="Required by"
            type="date"
            value={form.required_by_date ?? ''}
            onChange={(e) => setForm({ ...form, required_by_date: e.target.value })}
          />
          <TextArea
            id="pr-justification"
            labelText="Justification"
            value={form.justification ?? ''}
            onChange={(e) => setForm({ ...form, justification: e.target.value })}
          />

          {!isCreating && (
            <>
              <h5 style={{ marginTop: '1.5rem', marginBottom: '0.5rem' }}>Vendor Quotes</h5>
              {(form.vendors ?? []).length === 0 ? (
                <p style={{ color: 'var(--cds-text-secondary)' }}>No vendors added yet.</p>
              ) : (
                <Table size="sm">
                  <TableHead>
                    <TableRow>
                      <TableHeader>Vendor</TableHeader>
                      <TableHeader>Quote Status</TableHeader>
                      <TableHeader>Amount</TableHeader>
                      <TableHeader>Date</TableHeader>
                      <TableHeader>Notes</TableHeader>
                      <TableHeader></TableHeader>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {(form.vendors ?? []).map((v) => {
                      const draft = quoteEdits[v.vendor_id]
                      const hasDraft = !!draft
                      return (
                        <TableRow key={v.vendor_id}>
                          <TableCell>{v.vendor_name}</TableCell>
                          <TableCell>
                            <div style={{ minWidth: '140px' }}>
                              <Select
                                id={`pr-quote-status-${v.vendor_id}`}
                                labelText=""
                                hideLabel
                                size="sm"
                                value={draft?.quote_status ?? v.quote_status}
                                onChange={(e) => setQuoteDraft(v.vendor_id, { quote_status: e.target.value })}
                              >
                                {['Pending', 'Quoted', 'Selected', 'Declined'].map((s) => (
                                  <SelectItem key={s} value={s} text={s} />
                                ))}
                              </Select>
                            </div>
                          </TableCell>
                          <TableCell>
                            <div style={{ width: '110px' }}>
                              <NumberInput
                                id={`pr-quote-amount-${v.vendor_id}`}
                                label=""
                                hideLabel
                                size="sm"
                                min={0}
                                step={0.01}
                                value={draft?.quoted_amount ?? v.quoted_amount ?? 0}
                                onChange={(_e, { value }) => setQuoteDraft(v.vendor_id, { quoted_amount: Number(value) })}
                              />
                            </div>
                          </TableCell>
                          <TableCell>
                            <div style={{ width: '150px' }}>
                              <TextInput
                                id={`pr-quote-date-${v.vendor_id}`}
                                labelText=""
                                hideLabel
                                size="sm"
                                type="date"
                                value={draft?.quote_date ?? v.quote_date ?? ''}
                                onChange={(e) => setQuoteDraft(v.vendor_id, { quote_date: e.target.value })}
                              />
                            </div>
                          </TableCell>
                          <TableCell>
                            <div style={{ minWidth: '160px' }}>
                              <TextInput
                                id={`pr-quote-notes-${v.vendor_id}`}
                                labelText=""
                                hideLabel
                                size="sm"
                                value={draft?.quote_notes ?? v.quote_notes ?? ''}
                                onChange={(e) => setQuoteDraft(v.vendor_id, { quote_notes: e.target.value })}
                              />
                            </div>
                          </TableCell>
                          <TableCell>
                            <div style={{ display: 'flex', gap: '0.25rem' }}>
                              <Button
                                kind="ghost"
                                size="sm"
                                onClick={() => handleSaveQuote(v.vendor_id)}
                                disabled={!hasDraft || updateVendorQuoteMutation.isPending}
                              >
                                Save
                              </Button>
                              <Button kind="ghost" size="sm" onClick={() => handleRemoveVendor(v.vendor_id)} disabled={removeVendorMutation.isPending}>
                                Remove
                              </Button>
                            </div>
                          </TableCell>
                        </TableRow>
                      )
                    })}
                  </TableBody>
                </Table>
              )}
              <RelationManager
                title=""
                items={[]}
                onRemove={() => {}}
                options={availableVendors}
                selectedOptionId={addVendorId}
                onSelectOption={setAddVendorId}
                onAdd={handleAddVendor}
                addLoading={addVendorMutation.isPending}
                emptyMessage=""
              />

              {form.request_type === 'Material' ? (
                <RelationManager
                  title="Materials"
                  items={currentItems
                    .filter((i) => i.material_id !== undefined)
                    .map((i) => ({
                      id: i.material_id as number,
                      label: `${i.material_code} — ${i.material_name} (qty: ${i.quantity}${i.estimated_unit_cost ? `, ~$${i.estimated_unit_cost}/unit` : ''})`,
                    }))}
                  onRemove={handleRemoveMaterial}
                  removeLoading={removeMaterialMutation.isPending}
                  options={availableMaterials}
                  selectedOptionId={addMaterialId}
                  onSelectOption={setAddMaterialId}
                  extraFields={
                    <>
                      <div style={{ width: '100px' }}>
                        <NumberInput id="pr-add-qty" label="Qty" min={0.01} step={0.01} value={addQty} onChange={(_e, { value }) => setAddQty(Number(value))} />
                      </div>
                      <div style={{ width: '120px' }}>
                        <NumberInput
                          id="pr-add-unit-cost"
                          label="Est. $/unit"
                          min={0}
                          step={0.01}
                          value={addUnitCost}
                          onChange={(_e, { value }) => setAddUnitCost(Number(value))}
                        />
                      </div>
                    </>
                  }
                  onAdd={handleAddMaterial}
                  addLoading={addMaterialMutation.isPending}
                />
              ) : (
                <RelationManager
                  title="Services"
                  items={currentItems
                    .filter((i) => i.service_id !== undefined)
                    .map((i) => ({
                      id: i.service_id as number,
                      label: `${i.service_name}${i.estimated_cost ? ` (~$${i.estimated_cost})` : ''}`,
                    }))}
                  onRemove={handleRemoveService}
                  removeLoading={removeServiceMutation.isPending}
                  options={availableServices}
                  selectedOptionId={addServiceId}
                  onSelectOption={setAddServiceId}
                  extraFields={
                    <div style={{ width: '120px' }}>
                      <NumberInput id="pr-add-cost" label="Est. cost" min={0} step={0.01} value={addCost} onChange={(_e, { value }) => setAddCost(Number(value))} />
                    </div>
                  }
                  onAdd={handleAddService}
                  addLoading={addServiceMutation.isPending}
                />
              )}
            </>
          )}
        </EntityModal>
      )}
    </>
  )
}
