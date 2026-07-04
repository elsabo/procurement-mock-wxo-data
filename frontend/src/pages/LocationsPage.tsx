import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import { useLocations, useCreateLocation, useUpdateLocation, useDeleteLocation } from '../api/locations'
import type { Location } from '../api/types'

const HEADERS = [
  { key: 'name', header: 'Name' },
  { key: 'type', header: 'Type' },
  { key: 'city', header: 'City / State' },
  { key: 'country', header: 'Country' },
  { key: 'address', header: 'Address' },
]

const LOCATION_TYPES = ['Plant', 'Office', 'Warehouse', 'Distribution Center']

const NEW_LOCATION: Partial<Location> = { location_type: 'Plant', country: 'Mexico' }

export default function LocationsPage() {
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<Location | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<Location>>({})

  const { data, isLoading, error } = useLocations(typeFilter ? { location_type: typeFilter } : {})
  const createMutation = useCreateLocation()
  const updateMutation = useUpdateLocation()
  const deleteMutation = useDeleteLocation()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter(
      (loc) =>
        loc.name.toLowerCase().includes(q) ||
        (loc.city ?? '').toLowerCase().includes(q) ||
        (loc.state ?? '').toLowerCase().includes(q),
    )
  }, [data, search])

  function openModal(loc: Location) {
    setSelected(loc)
    setForm(loc)
  }

  function openCreateModal() {
    setIsCreating(true)
    setForm(NEW_LOCATION)
  }

  function closeModal() {
    setSelected(null)
    setIsCreating(false)
    setForm({})
  }

  function handleSave() {
    if (isCreating) {
      createMutation.mutate(form, { onSuccess: closeModal })
    } else if (selected) {
      updateMutation.mutate({ id: selected.location_id, data: form }, { onSuccess: closeModal })
    }
  }

  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete location "${selected.name}"?`)) return
    deleteMutation.mutate(selected.location_id, { onSuccess: closeModal })
  }

  const isModalOpen = !!selected || isCreating
  const canSave = !!form.name && !!form.address && !!form.location_type

  return (
    <>
      <DataTablePage
        title="Locations"
        headers={HEADERS}
        items={filtered}
        getId={(loc) => loc.location_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add location"
        renderRow={(loc) => ({
          name: <strong>{loc.name}</strong>,
          type: <Tag type="blue">{loc.location_type}</Tag>,
          city: [loc.city, loc.state].filter(Boolean).join(', ') || '—',
          country: loc.country,
          address: loc.address,
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search locations…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="location-type-filter"
              titleText=""
              label="All types"
              items={[null, ...LOCATION_TYPES]}
              itemToString={(item) => item ?? 'All types'}
              selectedItem={typeFilter}
              onChange={(e: { selectedItem: string | null }) => setTypeFilter(e.selectedItem)}
            />
          </>
        }
      />

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Location' : (selected as Location).name}
          label="Location"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={
            (createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null
          }
        >
          <TextInput
            id="loc-name"
            labelText="Name"
            value={form.name ?? ''}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
          <Select
            id="loc-type"
            labelText="Type"
            value={form.location_type ?? ''}
            onChange={(e) => setForm({ ...form, location_type: e.target.value })}
          >
            {LOCATION_TYPES.map((t) => (
              <SelectItem key={t} value={t} text={t} />
            ))}
          </Select>
          <TextInput id="loc-city" labelText="City" value={form.city ?? ''} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          <TextInput id="loc-state" labelText="State" value={form.state ?? ''} onChange={(e) => setForm({ ...form, state: e.target.value })} />
          <TextInput
            id="loc-country"
            labelText="Country"
            value={form.country ?? ''}
            onChange={(e) => setForm({ ...form, country: e.target.value })}
          />
          <TextInput
            id="loc-postal"
            labelText="Postal code"
            value={form.postal_code ?? ''}
            onChange={(e) => setForm({ ...form, postal_code: e.target.value })}
          />
          <TextInput
            id="loc-address"
            labelText="Address"
            value={form.address ?? ''}
            onChange={(e) => setForm({ ...form, address: e.target.value })}
          />
        </EntityModal>
      )}
    </>
  )
}
