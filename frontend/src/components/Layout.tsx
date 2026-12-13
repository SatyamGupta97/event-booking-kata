import { NavLink, Outlet } from 'react-router'
import { useAuth } from '../auth/AuthContext'
import { Button } from './ui'

const navLink = ({ isActive }: { isActive: boolean }) =>
  isActive ? 'underline decoration-2 underline-offset-[5px]' : 'no-underline hover:underline'

export function Layout() {
  const { account, logout } = useAuth()
  return (
    <div className="min-h-dvh">
      <header className="border-b-4 border-double border-ink">
        <div className="mx-auto flex max-w-[1200px] flex-wrap items-center justify-between gap-4 px-6 py-[18px]">
          <div className="flex flex-wrap items-baseline gap-7">
            <NavLink to="/events" className="font-display text-[30px] font-extrabold tracking-[0.04em] uppercase">
              Box Office
            </NavLink>
            <nav aria-label="Main" className="flex gap-5 font-mono text-[13px] tracking-[0.1em] uppercase">
              <NavLink to="/events" className={navLink}>
                Events
              </NavLink>
              <NavLink to="/bookings" className={navLink}>
                My bookings
              </NavLink>
              {account?.role === 'ADMIN' && (
                <NavLink to="/admin" className={navLink}>
                  Admin
                </NavLink>
              )}
            </nav>
          </div>
          <div className="flex items-center gap-4 font-mono text-xs tracking-[0.06em]">
            {account?.email && <span className="uppercase">{account.email}</span>}
            <Button variant="outline" onClick={logout} className="text-xs">
              Sign out
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto flex max-w-[1200px] flex-col gap-7 px-6 pt-10 pb-16">
        <Outlet />
      </main>
    </div>
  )
}
