import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import { useUsers, useCreateUser, useUpdateUser, useDeleteUser } from '../api/users'
import { useLocations } from '../api/locations'
import type { User } from '../api/types'

const HEADERS = [
  { key: 'name', header: 'Name' },
  { key: 'role', header: 'Role' },
  { key: 'location', header: 'Location' },
  { key: 'manager', header: 'Manager' },
]

const ROLES = ['Manager', 'Supervisor', 'Technician', 'Buyer', 'Analyst', 'Coordinator', 'Director', 'Engineer', 'Operator']

export default function UsersPage() {
  const [search, setSearch] = useState('')
  const [roleFilter, setRoleFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<User | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<User>>({})

  const { data, isLoading, error } = useUsers(roleFilter ? { role: roleFilter } : {})
  const { data: locations } = useLocations()
  const createMutation = useCreateUser()
  const updateMutation = useUpdateUser()
  const deleteMutation = useDeleteUser()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((u) => u.name.toLowerCase().includes(q))
  }, [data, search])

  function openModal(u: User) {
    setSelected(u)
    setForm(u)
  }
  function openCreateModal() {
    setIsCreating(true)
    setForm({})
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
      updateMutation.mutate({ id: selected.user_id, data: form }, { onSuccess: closeModal })
    }
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete user "${selected.name}"? This fails if they have subordinates.`)) return
    deleteMutation.mutate(selected.user_id, { onSuccess: closeModal })
  }

  const isModalOpen = !!selected || isCreating
  const canSave = !!form.name && !!form.role && !!form.location_id

  return (
    <>
      <DataTablePage
        title="Users"
        headers={HEADERS}
        items={filtered}
        getId={(u) => u.user_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add user"
        renderRow={(u) => ({
          name: (
            <>
              <strong>{u.name}</strong>
              {u.email && (
                <>
                  <br />
                  <small style={{ color: 'var(--cds-text-secondary)' }}>{u.email}</small>
                </>
              )}
            </>
          ),
          role: <Tag type="purple">{u.role}</Tag>,
          location: u.location_name ?? '—',
          manager: u.manager_name ?? '—',
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search users…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="role-filter"
              titleText=""
              label="All roles"
              items={[null, ...ROLES]}
              itemToString={(item) => item ?? 'All roles'}
              selectedItem={roleFilter}
              onChange={(e: { selectedItem: string | null }) => setRoleFilter(e.selectedItem)}
            />
          </>
        }
      />

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New User' : (selected as User).name}
          label="User"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          <TextInput id="u-name" labelText="Name" value={form.name ?? ''} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <Select id="u-role" labelText="Role" value={form.role ?? ''} onChange={(e) => setForm({ ...form, role: e.target.value })}>
            <SelectItem value="" text="— Select role —" />
            {ROLES.map((r) => (
              <SelectItem key={r} value={r} text={r} />
            ))}
          </Select>
          <TextInput id="u-email" labelText="Email" value={form.email ?? ''} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <Select
            id="u-location"
            labelText="Location"
            value={form.location_id ?? ''}
            onChange={(e) => setForm({ ...form, location_id: Number(e.target.value) })}
          >
            <SelectItem value="" text="— Select location —" />
            {locations?.map((l) => (
              <SelectItem key={l.location_id} value={l.location_id} text={l.name} />
            ))}
          </Select>
          <Select
            id="u-manager"
            labelText="Manager"
            value={form.manager_id ?? ''}
            onChange={(e) => setForm({ ...form, manager_id: e.target.value ? Number(e.target.value) : null })}
          >
            <SelectItem value="" text="— None —" />
            {data
              ?.filter((u) => u.user_id !== selected?.user_id)
              .map((u) => (
                <SelectItem key={u.user_id} value={u.user_id} text={u.name} />
              ))}
          </Select>
        </EntityModal>
      )}
    </>
  )
}
