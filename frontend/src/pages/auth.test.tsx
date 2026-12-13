import { screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { tokenStore } from '../api/token'
import { fakeToken } from '../test/fakeToken'
import { jsonResponse, mockFetch, requestBody } from '../test/http'
import { renderApp } from '../test/renderApp'

let fetchMock: ReturnType<typeof mockFetch>

beforeEach(() => {
  fetchMock = mockFetch()
})

describe('login', () => {
  it('sends a logged-out visitor to login, then back to the page they asked for', async () => {
    const token = fakeToken()
    fetchMock.mockResolvedValueOnce(jsonResponse(200, { access_token: token, token_type: 'bearer' }))
    const { user } = renderApp('/bookings')

    await user.type(screen.getByLabelText(/email/i), 'ana@example.com')
    await user.type(screen.getByLabelText(/password/i), 'secret-pass')
    await user.click(screen.getByRole('button', { name: /sign in/i }))

    expect(await screen.findByRole('heading', { name: /my bookings/i })).toBeInTheDocument()
    expect(requestBody(fetchMock, 0)).toEqual({ email: 'ana@example.com', password: 'secret-pass' })
    expect(tokenStore.get()).toBe(token)
    expect(screen.getByText('ana@example.com')).toBeInTheDocument()
  })

  it('shows the API message for wrong credentials and stays logged out', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(401, { detail: 'Invalid email or password' }))
    const { user } = renderApp('/login')

    await user.type(screen.getByLabelText(/email/i), 'ana@example.com')
    await user.type(screen.getByLabelText(/password/i), 'wrong-pass')
    await user.click(screen.getByRole('button', { name: /sign in/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password')
    expect(tokenStore.get()).toBeNull()
  })

  it('shows the email in the header trimmed and lowercased, as the account stores it', async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(200, { access_token: fakeToken(), token_type: 'bearer' }))
    const { user } = renderApp('/login')

    await user.type(screen.getByLabelText(/email/i), '  Ana@Example.COM ')
    await user.type(screen.getByLabelText(/password/i), 'secret-pass')
    await user.click(screen.getByRole('button', { name: /sign in/i }))

    expect(await screen.findByText('ana@example.com')).toBeInTheDocument()
  })

  it('signs out', async () => {
    tokenStore.set(fakeToken())
    const { user } = renderApp('/events')

    await user.click(await screen.findByRole('button', { name: /sign out/i }))

    expect(await screen.findByRole('button', { name: /sign in/i })).toBeInTheDocument()
    expect(tokenStore.get()).toBeNull()
  })
})

describe('header on phones', () => {
  it('keeps the email and sign out in the account menu', async () => {
    vi.stubGlobal('matchMedia', (query: string) => ({
      matches: true,
      media: query,
      addEventListener: () => undefined,
      removeEventListener: () => undefined,
    }))
    tokenStore.set(fakeToken())
    localStorage.setItem('accountEmail', 'ana@example.com')
    const { user } = renderApp('/events')

    const account = await screen.findByRole('button', { name: /account/i })
    expect(screen.queryByRole('button', { name: /sign out/i })).not.toBeInTheDocument()
    expect(screen.queryByText('ana@example.com')).not.toBeInTheDocument()

    await user.click(account)
    expect(account).toHaveAttribute('aria-expanded', 'true')
    expect(screen.getByText('ana@example.com')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: /sign out/i }))
    expect(await screen.findByRole('button', { name: /sign in/i })).toBeInTheDocument()
  })
})

describe('register', () => {
  it('creates the account, signs in and lands on events', async () => {
    const token = fakeToken()
    fetchMock
      .mockResolvedValueOnce(jsonResponse(201, { id: 1, name: 'Ana', email: 'ana@example.com', role: 'USER' }))
      .mockResolvedValueOnce(jsonResponse(200, { access_token: token, token_type: 'bearer' }))
    const { user } = renderApp('/register')

    await user.type(screen.getByLabelText(/name/i), 'Ana')
    await user.type(screen.getByLabelText(/email/i), 'ana@example.com')
    await user.type(screen.getByLabelText(/password/i), 'secret-pass')
    await user.click(screen.getByRole('button', { name: /create account/i }))

    expect(await screen.findByRole('heading', { name: /events/i })).toBeInTheDocument()
    expect(requestBody(fetchMock, 0)).toEqual({ name: 'Ana', email: 'ana@example.com', password: 'secret-pass' })
    expect(requestBody(fetchMock, 1)).toEqual({ email: 'ana@example.com', password: 'secret-pass' })
    expect(tokenStore.get()).toBe(token)
  })

  it('shows validation errors next to the field', async () => {
    fetchMock.mockResolvedValueOnce(
      jsonResponse(422, {
        detail: [{ type: 'string_too_short', loc: ['body', 'password'], msg: 'String should have at least 8 characters' }],
      }),
    )
    const { user } = renderApp('/register')

    await user.type(screen.getByLabelText(/name/i), 'Ana')
    await user.type(screen.getByLabelText(/email/i), 'ana@example.com')
    await user.type(screen.getByLabelText(/password/i), 'short')
    await user.click(screen.getByRole('button', { name: /create account/i }))

    const password = screen.getByLabelText(/password/i)
    expect(await screen.findByText('String should have at least 8 characters')).toBeInTheDocument()
    expect(password).toHaveAttribute('aria-invalid', 'true')
    expect(password).toHaveAccessibleDescription('String should have at least 8 characters')
    expect(tokenStore.get()).toBeNull()
  })
})
