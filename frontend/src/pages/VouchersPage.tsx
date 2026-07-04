import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import StatusTag from '../components/StatusTag'
import { useVouchers, useCreateVoucher, useUpdateVoucher, useDeleteVoucher } from '../api/vouchers'
import { useInventory } from '../api/inventory'
import { useUsers } from '../api/users'
import type { Voucher } from '../api/types'

const HEADERS = [
  { key: 'qr', header: 'QR Code' },
  { key: 'recipient', header: 'Recipient' },
  { key: 'material', header: 'Material' },
  { key: 'issued', header: 'Issue Date' },
  { key: 'expiry', header: 'Expiry Date' },
  { key: 'status', header: 'Status' },
]

const STATUSES = ['Active', 'Used', 'Expired', 'Cancelled']

function generateQrCode(): string {
  return `VCH-${Date.now()}-${Math.random().toString(36).slice(2, 8).toUpperCase()}`
}

interface NewVoucherForm {
  inventory_id?: number
  user_id?: number
  qr_code?: string
  issue_date?: string
  expiry_date?: string
}

export default function VouchersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<Voucher | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<Voucher> & NewVoucherForm>({})

  const { data, isLoading, error } = useVouchers(statusFilter ? { status: statusFilter } : {})
  const { data: inventory } = useInventory()
  const { data: users } = useUsers()
  const createMutation = useCreateVoucher()
  const updateMutation = useUpdateVoucher()
  const deleteMutation = useDeleteVoucher()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((v) => v.qr_code.toLowerCase().includes(q))
  }, [data, search])

  function openModal(v: Voucher) {
    setSelected(v)
    setForm(v)
  }
  function openCreateModal() {
    setIsCreating(true)
    setForm({ qr_code: generateQrCode(), issue_date: new Date().toISOString().slice(0, 10) })
  }
  function closeModal() {
    setSelected(null)
    setIsCreating(false)
    setForm({})
  }
  function handleSave() {
    if (isCreating) {
      if (!form.inventory_id || !form.user_id || !form.qr_code || !form.issue_date || !form.expiry_date) return
      createMutation.mutate(
        {
          inventory_id: form.inventory_id,
          user_id: form.user_id,
          qr_code: form.qr_code,
          issue_date: form.issue_date,
          expiry_date: form.expiry_date,
        },
        { onSuccess: closeModal },
      )
    } else if (selected) {
      updateMutation.mutate(
        { id: selected.voucher_id, data: { status: form.status, expiry_date: form.expiry_date } },
        { onSuccess: closeModal },
      )
    }
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete voucher "${selected.qr_code}"?`)) return
    deleteMutation.mutate(selected.voucher_id, { onSuccess: closeModal })
  }

  const isModalOpen = !!selected || isCreating
  const canSave = !!form.inventory_id && !!form.user_id && !!form.qr_code && !!form.issue_date && !!form.expiry_date

  return (
    <>
      <DataTablePage
        title="Vouchers"
        headers={HEADERS}
        items={filtered}
        getId={(v) => v.voucher_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add voucher"
        renderRow={(v) => ({
          qr: <code>{v.qr_code.slice(0, 20)}</code>,
          recipient: v.user_name ?? '—',
          material: v.material_name ?? '—',
          issued: v.issue_date,
          expiry: v.expiry_date,
          status: (
            <StatusTag
              status={v.status}
              colorMap={{ Active: 'green', Used: 'gray', Expired: 'red' }}
            />
          ),
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search QR code…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="voucher-status-filter"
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
          title={isCreating ? 'New Voucher' : (selected as Voucher).qr_code}
          label="Voucher"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          {isCreating ? (
            <>
              <Select
                id="v-inventory"
                labelText="Inventory item"
                value={form.inventory_id ?? ''}
                onChange={(e) => setForm({ ...form, inventory_id: Number(e.target.value) })}
              >
                <SelectItem value="" text="— Select inventory item —" />
                {inventory?.map((i) => (
                  <SelectItem key={i.inventory_id} value={i.inventory_id} text={`${i.material_code} @ ${i.location_name}`} />
                ))}
              </Select>
              <Select
                id="v-recipient-select"
                labelText="Recipient"
                value={form.user_id ?? ''}
                onChange={(e) => setForm({ ...form, user_id: Number(e.target.value) })}
              >
                <SelectItem value="" text="— Select recipient —" />
                {users?.map((u) => (
                  <SelectItem key={u.user_id} value={u.user_id} text={u.name} />
                ))}
              </Select>
              <TextInput id="v-qr" labelText="QR code" value={form.qr_code ?? ''} onChange={(e) => setForm({ ...form, qr_code: e.target.value })} />
              <TextInput
                id="v-issue-date"
                labelText="Issue date"
                type="date"
                value={form.issue_date ?? ''}
                onChange={(e) => setForm({ ...form, issue_date: e.target.value })}
              />
              <TextInput
                id="v-expiry-new"
                labelText="Expiry date"
                type="date"
                value={form.expiry_date ?? ''}
                onChange={(e) => setForm({ ...form, expiry_date: e.target.value })}
              />
            </>
          ) : (
            <>
              <TextInput id="v-recipient" labelText="Recipient" value={selected?.user_name ?? '—'} readOnly />
              <TextInput id="v-material" labelText="Material" value={selected?.material_name ?? '—'} readOnly />
              <TextInput id="v-issued" labelText="Issue date" value={selected?.issue_date ?? ''} readOnly />
              <Select id="v-status" labelText="Status" value={form.status ?? ''} onChange={(e) => setForm({ ...form, status: e.target.value })}>
                {STATUSES.map((s) => (
                  <SelectItem key={s} value={s} text={s} />
                ))}
              </Select>
              <TextInput
                id="v-expiry"
                labelText="Expiry date"
                type="date"
                value={form.expiry_date ?? ''}
                onChange={(e) => setForm({ ...form, expiry_date: e.target.value })}
              />
            </>
          )}
        </EntityModal>
      )}
    </>
  )
}
