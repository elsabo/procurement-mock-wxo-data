import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import StatusTag from '../components/StatusTag'
import {
  useAgreements,
  useUpdateAgreement,
  useDeleteAgreement,
  useAddAgreementMaterial,
  useRemoveAgreementMaterial,
  useAddAgreementService,
  useRemoveAgreementService,
} from '../api/agreements'
import { useMaterials } from '../api/materials'
import { useServices } from '../api/services'
import type { Agreement } from '../api/types'

const HEADERS = [
  { key: 'name', header: 'Agreement' },
  { key: 'location', header: 'Location' },
  { key: 'dates', header: 'Start / End' },
  { key: 'counts', header: 'Materials / Services' },
  { key: 'status', header: 'Status' },
]

const STATUSES = ['Active', 'Expired', 'Cancelled']
const STATUS_COLORS = { Active: 'green', Expired: 'red', Cancelled: 'gray' } as const

export default function AgreementsPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<Agreement | null>(null)
  const [form, setForm] = useState<Partial<Agreement>>({})
  const [addMaterialId, setAddMaterialId] = useState<number | null>(null)
  const [addServiceId, setAddServiceId] = useState<number | null>(null)

  const { data, isLoading, error } = useAgreements(statusFilter ? { status: statusFilter } : {})
  const { data: materials } = useMaterials()
  const { data: services } = useServices()
  const updateMutation = useUpdateAgreement()
  const deleteMutation = useDeleteAgreement()
  const addMaterialMutation = useAddAgreementMaterial()
  const removeMaterialMutation = useRemoveAgreementMaterial()
  const addServiceMutation = useAddAgreementService()
  const removeServiceMutation = useRemoveAgreementService()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((a) => a.agreement_name.toLowerCase().includes(q))
  }, [data, search])

  function openModal(a: Agreement) {
    setSelected(a)
    setForm(a)
    setAddMaterialId(null)
    setAddServiceId(null)
  }
  function closeModal() {
    setSelected(null)
    setForm({})
  }
  function handleSave() {
    if (!selected) return
    updateMutation.mutate(
      { id: selected.agreement_id, data: { agreement_name: form.agreement_name, end_date: form.end_date ?? null, status: form.status } },
      { onSuccess: closeModal },
    )
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete agreement "${selected.agreement_name}"?`)) return
    deleteMutation.mutate(selected.agreement_id, { onSuccess: closeModal })
  }
  function handleAddMaterial() {
    if (!selected || !addMaterialId) return
    addMaterialMutation.mutate(
      { id: selected.agreement_id, material_id: addMaterialId },
      { onSuccess: (updated) => { setForm(updated); setAddMaterialId(null) } },
    )
  }
  function handleRemoveMaterial(materialId: number) {
    if (!selected) return
    removeMaterialMutation.mutate({ id: selected.agreement_id, materialId }, { onSuccess: (updated) => setForm(updated) })
  }
  function handleAddService() {
    if (!selected || !addServiceId) return
    addServiceMutation.mutate(
      { id: selected.agreement_id, service_id: addServiceId },
      { onSuccess: (updated) => { setForm(updated); setAddServiceId(null) } },
    )
  }
  function handleRemoveService(serviceId: number) {
    if (!selected) return
    removeServiceMutation.mutate({ id: selected.agreement_id, serviceId }, { onSuccess: (updated) => setForm(updated) })
  }

  const materialIds = form.materials ?? []
  const serviceIds = form.services ?? []
  const materialById = new Map((materials ?? []).map((m) => [m.material_id, m]))
  const serviceById = new Map((services ?? []).map((s) => [s.service_id, s]))
  const linkedMaterials = materialIds.map((id) => materialById.get(id)).filter((m): m is NonNullable<typeof m> => !!m)
  const linkedServices = serviceIds.map((id) => serviceById.get(id)).filter((s): s is NonNullable<typeof s> => !!s)
  const availableMaterials = (materials ?? [])
    .filter((m) => !materialIds.includes(m.material_id))
    .map((m) => ({ id: m.material_id, label: `${m.internal_code} — ${m.short_description}` }))
  const availableServices = (services ?? [])
    .filter((s) => !serviceIds.includes(s.service_id))
    .map((s) => ({ id: s.service_id, label: s.short_description }))

  return (
    <>
      <DataTablePage
        title="Agreements"
        headers={HEADERS}
        items={filtered}
        getId={(a) => a.agreement_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        renderRow={(a) => ({
          name: <strong>{a.agreement_name}</strong>,
          location: a.location_name ?? '—',
          dates: `${a.start_date} → ${a.end_date ?? '—'}`,
          counts: (
            <>
              <Tag type="blue">{a.materials.length} materials</Tag> <Tag type="teal">{a.services.length} services</Tag>
            </>
          ),
          status: <StatusTag status={a.status} colorMap={STATUS_COLORS} />,
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search agreements…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="agr-status-filter"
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

      {selected && (
        <EntityModal
          open={!!selected}
          onClose={closeModal}
          title={selected.agreement_name}
          label="Agreement"
          onSave={handleSave}
          saveLoading={updateMutation.isPending}
          onDelete={handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={updateMutation.error ? (updateMutation.error as Error).message : null}
        >
          <TextInput
            id="agr-name"
            labelText="Agreement name"
            value={form.agreement_name ?? ''}
            onChange={(e) => setForm({ ...form, agreement_name: e.target.value })}
          />
          <Select id="agr-status" labelText="Status" value={form.status ?? ''} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            {STATUSES.map((s) => (
              <SelectItem key={s} value={s} text={s} />
            ))}
          </Select>
          <TextInput id="agr-location" labelText="Location" value={selected.location_name ?? '—'} readOnly />
          <TextInput id="agr-start" labelText="Start date" value={selected.start_date} readOnly />
          <TextInput
            id="agr-end"
            labelText="End date"
            type="date"
            value={form.end_date ?? ''}
            onChange={(e) => setForm({ ...form, end_date: e.target.value })}
          />

          <RelationManager
            title="Materials"
            items={linkedMaterials.map((m) => ({ id: m.material_id, label: `${m.internal_code} — ${m.short_description}` }))}
            onRemove={handleRemoveMaterial}
            removeLoading={removeMaterialMutation.isPending}
            options={availableMaterials}
            selectedOptionId={addMaterialId}
            onSelectOption={setAddMaterialId}
            onAdd={handleAddMaterial}
            addLoading={addMaterialMutation.isPending}
          />
          <RelationManager
            title="Services"
            items={linkedServices.map((s) => ({ id: s.service_id, label: s.short_description }))}
            onRemove={handleRemoveService}
            removeLoading={removeServiceMutation.isPending}
            options={availableServices}
            selectedOptionId={addServiceId}
            onSelectOption={setAddServiceId}
            onAdd={handleAddService}
            addLoading={addServiceMutation.isPending}
          />
        </EntityModal>
      )}
    </>
  )
}
