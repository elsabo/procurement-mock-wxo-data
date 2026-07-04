import { useMemo, useState } from 'react'
import { TableToolbarSearch, TextInput, TextArea, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import { useServices, useCreateService, useUpdateService, useDeleteService } from '../api/services'
import { useVendors } from '../api/vendors'
import type { Service } from '../api/types'

const HEADERS = [
  { key: 'description', header: 'Description' },
  { key: 'vendors', header: 'Vendors' },
]

export default function ServicesPage() {
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState<Service | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<Service>>({})
  const [addVendorId, setAddVendorId] = useState<number | null>(null)

  const { data, isLoading, error } = useServices()
  const { data: vendors } = useVendors()
  const createMutation = useCreateService()
  const updateMutation = useUpdateService()
  const deleteMutation = useDeleteService()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter(
      (s) => s.short_description.toLowerCase().includes(q) || (s.long_description ?? '').toLowerCase().includes(q),
    )
  }, [data, search])

  function openModal(s: Service) {
    setSelected(s)
    setForm(s)
    setAddVendorId(null)
  }
  function openCreateModal() {
    setIsCreating(true)
    setForm({})
    setAddVendorId(null)
  }
  function closeModal() {
    setSelected(null)
    setIsCreating(false)
    setForm({})
  }
  function handleSave() {
    const data = { short_description: form.short_description, long_description: form.long_description }
    if (isCreating) {
      createMutation.mutate(data, { onSuccess: closeModal })
    } else if (selected) {
      updateMutation.mutate({ id: selected.service_id, data }, { onSuccess: closeModal })
    }
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete service "${selected.short_description}"?`)) return
    deleteMutation.mutate(selected.service_id, { onSuccess: closeModal })
  }

  function currentVendorIds(): number[] {
    return (form.vendors as number[] | undefined) ?? []
  }

  function handleAddVendor() {
    if (!selected || !addVendorId) return
    const next = [...currentVendorIds(), addVendorId]
    updateMutation.mutate(
      { id: selected.service_id, data: { vendor_ids: next } },
      { onSuccess: (updated) => { setForm(updated); setAddVendorId(null) } },
    )
  }

  function handleRemoveVendor(vendorId: number) {
    if (!selected) return
    const next = currentVendorIds().filter((id) => id !== vendorId)
    updateMutation.mutate({ id: selected.service_id, data: { vendor_ids: next } }, { onSuccess: (updated) => setForm(updated) })
  }

  const vendorById = new Map((vendors ?? []).map((v) => [v.vendor_id, v]))
  const linkedVendors = currentVendorIds()
    .map((id) => vendorById.get(id))
    .filter((v): v is NonNullable<typeof v> => !!v)
  const availableVendors = (vendors ?? [])
    .filter((v) => !currentVendorIds().includes(v.vendor_id))
    .map((v) => ({ id: v.vendor_id, label: v.vendor_name }))

  const isModalOpen = !!selected || isCreating
  const canSave = !!form.short_description

  return (
    <>
      <DataTablePage
        title="Services"
        headers={HEADERS}
        items={filtered}
        getId={(s) => s.service_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add service"
        renderRow={(s) => ({
          description: (
            <>
              <strong>{s.short_description}</strong>
              {s.long_description && (
                <>
                  <br />
                  <small style={{ color: 'var(--cds-text-secondary)' }}>
                    {s.long_description.slice(0, 100)}
                    {s.long_description.length > 100 ? '…' : ''}
                  </small>
                </>
              )}
            </>
          ),
          vendors: (
            <>
              {(s.vendor_names ?? []).slice(0, 2).map((name) => (
                <Tag key={name} type="teal" style={{ marginRight: '0.25rem' }}>
                  {name}
                </Tag>
              ))}
              {(s.vendor_names ?? []).length > 2 && <small>+{(s.vendor_names ?? []).length - 2} more</small>}
            </>
          ),
        })}
        toolbar={<TableToolbarSearch persistent placeholder="Search services…" onChange={(_e, value) => setSearch(value ?? '')} />}
      />

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Service' : (selected as Service).short_description}
          label="Service"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          <TextInput
            id="svc-short"
            labelText="Short description"
            value={form.short_description ?? ''}
            onChange={(e) => setForm({ ...form, short_description: e.target.value })}
          />
          <TextArea
            id="svc-long"
            labelText="Long description"
            value={form.long_description ?? ''}
            onChange={(e) => setForm({ ...form, long_description: e.target.value })}
          />

          {!isCreating && (
            <RelationManager
              title="Vendors"
              items={linkedVendors.map((v) => ({ id: v.vendor_id, label: v.vendor_name }))}
              onRemove={handleRemoveVendor}
              removeLoading={updateMutation.isPending}
              options={availableVendors}
              selectedOptionId={addVendorId}
              onSelectOption={setAddVendorId}
              onAdd={handleAddVendor}
              addLoading={updateMutation.isPending}
            />
          )}
        </EntityModal>
      )}
    </>
  )
}
