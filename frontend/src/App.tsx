import { useState } from 'react'
import { Routes, Route, useLocation, useNavigate } from 'react-router-dom'
import './App.scss'

import {
  Header,
  HeaderContainer,
  HeaderMenuButton,
  HeaderName,
  HeaderNavigation,
  HeaderMenuItem,
  HeaderGlobalBar,
  HeaderGlobalAction,
  HeaderPanel,
  SkipToContent,
  SideNav,
  SideNavItems,
  SideNavLink,
  Content,
  Theme,
  Button,
} from '@carbon/react'
import { UserAvatar } from '@carbon/icons-react'
import { NAV_ENTRIES } from './nav'
import { useAuth } from './auth/AuthContext'
import WxoChat from './components/WxoChat'
import LoginPage from './pages/LoginPage'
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

function AuthenticatedApp() {
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const [isSideNavExpanded, setIsSideNavExpanded] = useState(false)
  const [isAccountPanelExpanded, setIsAccountPanelExpanded] = useState(false)

  return (
    <Theme theme="g10">
      <WxoChat />
      <HeaderContainer
        render={() => (
          <>
            <Header aria-label="CEMEX Procurement System">
              <SkipToContent />
              <HeaderMenuButton
                aria-label={isSideNavExpanded ? 'Close menu' : 'Open menu'}
                onClick={() => setIsSideNavExpanded((v) => !v)}
                isActive={isSideNavExpanded}
                aria-expanded={isSideNavExpanded}
              />

              <HeaderName
                href="/"
                prefix="CEMEX"
                onClick={(e) => { e.preventDefault(); navigate('/') }}
              >
                Procurement System
              </HeaderName>
              <HeaderNavigation aria-label="CEMEX Procurement System">
                <HeaderMenuItem
                  isActive={location.pathname === '/'}
                  onClick={(e: React.MouseEvent) => {
                    e.preventDefault()
                    navigate('/')
                  }}
                  href="/"
                >
                  Dashboard
                </HeaderMenuItem>
              </HeaderNavigation>
              <HeaderGlobalBar>
                <HeaderGlobalAction
                  aria-label="Account"
                  isActive={isAccountPanelExpanded}
                  onClick={() => setIsAccountPanelExpanded((v) => !v)}
                  tooltipAlignment="end"
                >
                  <UserAvatar size={20} />
                </HeaderGlobalAction>
              </HeaderGlobalBar>
              <HeaderPanel expanded={isAccountPanelExpanded} aria-label="Account panel">
                <div style={{ padding: '1rem' }}>
                  <p style={{ fontWeight: 600, margin: 0 }}>{user?.name}</p>
                  <p style={{ color: 'var(--cds-text-secondary)', margin: '0 0 1rem' }}>
                    {user?.role} · {user?.email}
                  </p>
                  <Button
                    kind="secondary"
                    size="sm"
                    style={{ width: '100%', maxWidth: 'none' }}
                    onClick={() => {
                      setIsAccountPanelExpanded(false)
                      logout()
                    }}
                  >
                    Log out
                  </Button>
                </div>
              </HeaderPanel>
            </Header>
            <SideNav
              aria-label="Main navigation"
              className="app-side-nav"
              defaultExpanded={false}
              expanded={isSideNavExpanded}
              isChildOfHeader={true}
              isPersistent={true}
              isFixedNav={false}
              isRail={true}
            >
              <SideNavItems>
                {NAV_ENTRIES.map((entry) => (
                  <SideNavLink
                    key={entry.path}
                    href={entry.path}
                    isActive={location.pathname === entry.path}
                    renderIcon={entry.icon}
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
      <Content
        style={{
          // Carbon's SideNav is always `position: fixed`; it only gets a matching
          // margin-left on Content via CSS above the 1056px ("lg") breakpoint —
          // below that, `isPersistent` has no effect and the nav floats on top of
          // Content without resizing it. Drive the margin from our own toggle
          // state instead so the layout pushes (never overlaps) at any width.
          marginLeft: isSideNavExpanded ? '16rem' : '3rem',
          transition: 'margin-left 110ms cubic-bezier(0.2, 0, 1, 0.9)',
        }}
      >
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

function App() {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) return null
  if (!isAuthenticated) return <LoginPage />

  return <AuthenticatedApp />
}

export default App
