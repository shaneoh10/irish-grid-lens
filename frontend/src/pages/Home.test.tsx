import { render, screen } from '@testing-library/react'
import { Home } from './Home'

describe('Home', () => {
  it('shows the coming soon badge', () => {
    render(<Home />)
    expect(screen.getByText(/coming soon/i)).toBeInTheDocument()
  })
})
