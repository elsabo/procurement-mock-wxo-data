import { useMemo, useState } from 'react'
import { TableToolbarSearch, TextInput } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import { useVendors, useCreateVendor, useUpdateVendor, useDeleteVendor } from '../api/vendors'
import { useLocations } from '../api/locations'
import type { Vendor } from '../api/types'

const HEADERS = [
  { key: 'name', header: 'Vendor Name' },
  { key: 'contact', header: 'Contact' },
  { key: 'email', header: 'Email' },
  { key: 'phone', header: 'Phone' },
]

export default function VendorsPage() {
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState<Vendor | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<Vendor>>({})
  const [addLocationId, setAddLocationId] = useState<number | null>(null)

  const { data, isLoading, error } = useVendors()
  const { data: locations } = useLocations()
  const createMutation = useCreateVendor()
  const updateMutation = useUpdateVendor()
  const deleteMutation = useDeleteVendor()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((v) => v.vendor_name.toLowerCase().includes(q) || (v.contact_name ?? '').toLowerCase().includes(q))
  }, [data, search])

  function openModal(v: Vendor) {
    setSelected(v)
    setForm(v)
    setAddLocationId(null)
  }
  function openCreateModal() {
    setIsCreating(true)
    setForm({})
    setAddLocationId(null)
  }
  function closeModal() {
    setSelected(null)
    setIsCreating(false)
    setForm({})
  }
  function handleSave() {
    const data = {
      vendor_name: form.vendor_name,
      contact_name: form.contact_name,
      contact_email: form.contact_email,
      contact_phone: form.contact_phone,
      address: form.address,
    }
    if (isCreating) {
      createMutation.mutate(data, { onSuccess: closeModal })
    } else if (selected) {
      updateMutation.mutate({ id: selected.vendor_id, data }, { onSuccess: closeModal })
    }
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete vendor "${selected.vendor_name}"?`)) return
    deleteMutation.mutate(selected.vendor_id, { onSuccess: closeModal })
  }

  function currentLocationIds(): number[] {
    return (form.locations as number[] | undefined) ?? []
  }

  function handleAddLocation() {
    if (!selected || !addLocationId) return
    const next = [...currentLocationIds(), addLocationId]
    updateMutation.mutate(
      { id: selected.vendor_id, data: { location_ids: next } },
      {
        onSuccess: (updated) => {
          setForm(updated)
          setAddLocationId(null)
        },
      },
    )
  }

  function handleRemoveLocation(locationId: number) {
    if (!selected) return
    const next = currentLocationIds().filter((id) => id !== locationId)
    updateMutation.mutate(
      { id: selected.vendor_id, data: { location_ids: next } },
      { onSuccess: (updated) => setForm(updated) },
    )
  }

  const locationNameById = new Map((locations ?? []).map((l) => [l.location_id, l]))
  const linkedLocations = currentLocationIds()
    .map((id) => locationNameById.get(id))
    .filter((l): l is NonNullable<typeof l> => !!l)
  const availableLocations = (locations ?? [])
    .filter((l) => !currentLocationIds().includes(l.location_id))
    .map((l) => ({ id: l.location_id, label: `${l.name} (${l.location_type})` }))

  const isModalOpen = !!selected || isCreating
  const canSave = !!form.vendor_name

  return (
    <>
      <DataTablePage
        title="Vendors"
        headers={HEADERS}
        items={filtered}
        getId={(v) => v.vendor_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add vendor"
        renderRow={(v) => ({
          name: <strong>{v.vendor_name}</strong>,
          contact: v.contact_name ?? '—',
          email: v.contact_email ?? '—',
          phone: v.contact_phone ?? '—',
        })}
        toolbar={<TableToolbarSearch persistent placeholder="Search vendors…" onChange={(_e, value) => setSearch(value ?? '')} />}
      />

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Vendor' : (selected as Vendor).vendor_name}
          label="Vendor"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          <TextInput
            id="ven-name"
            labelText="Vendor name"
            value={form.vendor_name ?? ''}
            onChange={(e) => setForm({ ...form, vendor_name: e.target.value })}
          />
          <TextInput
            id="ven-contact"
            labelText="Contact name"
            value={form.contact_name ?? ''}
            onChange={(e) => setForm({ ...form, contact_name: e.target.value })}
          />
          <TextInput
            id="ven-email"
            labelText="Contact email"
            value={form.contact_email ?? ''}
            onChange={(e) => setForm({ ...form, contact_email: e.target.value })}
          />
          <TextInput
            id="ven-phone"
            labelText="Contact phone"
            value={form.contact_phone ?? ''}
            onChange={(e) => setForm({ ...form, contact_phone: e.target.value })}
          />
          <TextInput
            id="ven-address"
            labelText="Address"
            value={form.address ?? ''}
            onChange={(e) => setForm({ ...form, address: e.target.value })}
          />

          {!isCreating && (
            <RelationManager
              title="Locations"
              items={linkedLocations.map((l) => ({ id: l.location_id, label: `${l.name} (${l.location_type})` }))}
              onRemove={handleRemoveLocation}
              removeLoading={updateMutation.isPending}
              options={availableLocations}
              selectedOptionId={addLocationId}
              onSelectOption={setAddLocationId}
              onAdd={handleAddLocation}
              addLoading={updateMutation.isPending}
            />
          )}
        </EntityModal>
      )}
    </>
  )
}
