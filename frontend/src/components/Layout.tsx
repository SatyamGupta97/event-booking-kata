import { NavLink, Outlet } from 'react-router'
import { useAuth } from '../auth/useAuth'
import { useMediaQuery } from '../lib/useMediaQuery'
import { AccountMenu } from './AccountMenu'
import { Button } from './ui'

const navLink = ({ isActive }: { isActive: boolean }) =>
  `py-3 ${isActive ? 'underline decoration-2 underline-offset-[5px]' : 'no-underline hover:underline'}`

export function Layout() {
  const { account, logout } = useAuth()
  const phone = useMediaQuery('(max-width: 639px)')
  const email = account?.email ?? ''

  return (
    <div className="min-h-dvh">
      <header className="border-b-4 border-double border-ink">
        <div className="mx-auto flex max-w-[1200px] items-center justify-between gap-3 px-4 py-2.5 max-[359px]:gap-2 max-[359px]:px-3 sm:flex-wrap sm:gap-4 sm:px-6 sm:py-[18px]">
          <div className="flex min-w-0 items-baseline gap-3 max-[359px]:gap-2 sm:flex-wrap sm:gap-7">
            <NavLink
              to="/events"
              className="font-display text-[22px] font-extrabold whitespace-nowrap tracking-[0.04em] uppercase max-[359px]:text-lg sm:text-[30px]"
            >
              Box Office
            </NavLink>
            <nav
              aria-label="Main"
              className="flex gap-3 font-mono text-[11px] tracking-[0.06em] whitespace-nowrap uppercase max-[359px]:gap-2 max-[359px]:text-[10px] max-[359px]:tracking-normal sm:gap-5 sm:text-[13px] sm:tracking-[0.1em]"
            >
              <NavLink to="/events" className={navLink}>
                Events
              </NavLink>
              <NavLink to="/bookings" className={navLink}>
                {phone ? 'Bookings' : 'My bookings'}
              </NavLink>
              {account?.role === 'ADMIN' && (
                <NavLink to="/admin" className={navLink}>
                  Admin
                </NavLink>
              )}
            </nav>
          </div>
          {phone ? (
            <AccountMenu email={email} onSignOut={logout} />
          ) : (
            <div className="flex items-center gap-4 font-mono text-xs tracking-[0.06em]">
              {email && <span className="uppercase">{email}</span>}
              <Button variant="outline" onClick={logout} className="text-xs">
                Sign out
              </Button>
            </div>
          )}
        </div>
      </header>
      <main className="mx-auto flex max-w-[1200px] flex-col gap-7 px-6 pt-10 pb-16">
        <Outlet />
      </main>
    </div>
  )
}
