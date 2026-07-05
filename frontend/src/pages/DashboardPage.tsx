import { useQuery } from '@tanstack/react-query'
import { Grid, Column, Tile, InlineLoading, InlineNotification } from '@carbon/react'
import { api } from '../api/client'
import type { Stats } from '../api/types'

interface StatCard {
  label: string
  value: (s: Stats) => number
  subtext?: (s: Stats) => string
}

// Mirrors the original stat cards on app/templates/dashboard/index.html.
const CARDS: StatCard[] = [
  { label: 'Locations', value: (s) => s.locations },
  { label: 'Users', value: (s) => s.users },
  { label: 'Vendors', value: (s) => s.vendors },
  { label: 'Materials', value: (s) => s.materials },
  { label: 'Services', value: (s) => s.services },
  {
    label: 'Inventory Items',
    value: (s) => s.inventory_items,
    subtext: (s) => `${s.low_stock_items} low stock`,
  },
  {
    label: 'Maintenance Orders',
    value: (s) => s.maintenance_orders,
    subtext: (s) => `${s.active_maintenance_orders} active`,
  },
  {
    label: 'Purchase Orders',
    value: (s) => s.purchase_orders,
    subtext: (s) => `${s.active_purchase_orders} active`,
  },
  {
    label: 'Purchase Requests',
    value: (s) => s.purchase_requests,
    subtext: (s) => `${s.active_purchase_requests} active`,
  },
  {
    label: 'Vouchers',
    value: (s) => s.vouchers,
    subtext: (s) => `${s.active_vouchers} active`,
  },
  {
    label: 'Agreements',
    value: (s) => s.agreements,
    subtext: (s) => `${s.active_agreements} active`,
  },
]

export default function DashboardPage() {
  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['stats'],
    queryFn: () => api.get<Stats>('/stats'),
  })

  if (isLoading) return <InlineLoading description="Loading dashboard…" />
  if (isError) {
    return (
      <InlineNotification
        kind="error"
        title="Failed to load dashboard"
        subtitle={(error as Error).message}
        lowContrast
      />
    )
  }
  if (!data) return null

  return (
    <div>
      <h1 style={{ marginBottom: '1rem' }}>Procurement Dashboard</h1>
      <Grid narrow>
        {CARDS.map((card) => (
          <Column key={card.label} sm={4} md={4} lg={4} style={{ marginBottom: '1rem' }}>
            <Tile>
              <h4>{card.label}</h4>
              <p style={{ fontSize: '2rem', fontWeight: 600 }}>{card.value(data)}</p>
              {card.subtext && <p style={{ color: 'var(--cds-text-secondary)' }}>{card.subtext(data)}</p>}
            </Tile>
          </Column>
        ))}
      </Grid>
    </div>
  )
}
