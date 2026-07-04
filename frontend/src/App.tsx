import { useState } from 'react'
import { Routes, Route, useLocation, useNavigate } from 'react-router-dom'
import {
  Header,
  HeaderContainer,
  HeaderMenuButton,
  HeaderName,
  SkipToContent,
  SideNav,
  SideNavItems,
  SideNavLink,
  Content,
  Theme,
} from '@carbon/react'
import { NAV_ENTRIES } from './nav'
import DashboardPage from './pages/DashboardPage'
import LocationsPage from './pages/LocationsPage'
import UsersPage from './pages/UsersPage'
import VendorsPage from './pages/VendorsPage'
import MaterialsPage from './pages/MaterialsPage'
import ServicesPage from './pages/ServicesPage'
import InventoryPage from './pages/InventoryPage'
import MaintenanceOrdersPage from './pages/MaintenanceOrdersPage'
import PurchaseOrdersPage from './pages/PurchaseOrdersPage'
import PurchaseRequestsPage from './pages/PurchaseRequestsPage'
import VouchersPage from './pages/VouchersPage'
import AgreementsPage from './pages/AgreementsPage'

function App() {
  const location = useLocation()
  const navigate = useNavigate()
  const [isSideNavExpanded, setIsSideNavExpanded] = useState(true)

  return (
    <Theme theme="g10">
      <HeaderContainer
        render={() => (
          <>
            <Header aria-label="CEMEX Procurement System">
              <SkipToContent />
              <HeaderMenuButton
                aria-label={isSideNavExpanded ? 'Close menu' : 'Open menu'}
                onClick={() => setIsSideNavExpanded((v) => !v)}
                isActive={isSideNavExpanded}
              />
              <HeaderName
                href="/"
                prefix="CEMEX"
                onClick={(e) => {
                  e.preventDefault()
                  navigate('/')
                }}
              >
                Procurement System
              </HeaderName>
            </Header>
            <SideNav
              aria-label="Main navigation"
              expanded={isSideNavExpanded}
              isPersistent
              onOverlayClick={() => setIsSideNavExpanded(false)}
            >
              <SideNavItems>
                {NAV_ENTRIES.map((entry) => (
                  <SideNavLink
                    key={entry.path}
                    href={entry.path}
                    isActive={location.pathname === entry.path}
                    onClick={(e: React.MouseEvent) => {
                      e.preventDefault()
                      navigate(entry.path)
                    }}
                  >
                    {entry.label}
                  </SideNavLink>
                ))}
              </SideNavItems>
            </SideNav>
          </>
        )}
      />
      <Content>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/locations" element={<LocationsPage />} />
          <Route path="/users" element={<UsersPage />} />
          <Route path="/vendors" element={<VendorsPage />} />
          <Route path="/materials" element={<MaterialsPage />} />
          <Route path="/services" element={<ServicesPage />} />
          <Route path="/inventory" element={<InventoryPage />} />
          <Route path="/maintenance-orders" element={<MaintenanceOrdersPage />} />
          <Route path="/purchase-orders" element={<PurchaseOrdersPage />} />
          <Route path="/purchase-requests" element={<PurchaseRequestsPage />} />
          <Route path="/vouchers" element={<VouchersPage />} />
          <Route path="/agreements" element={<AgreementsPage />} />
        </Routes>
      </Content>
    </Theme>
  )
}

export default App
