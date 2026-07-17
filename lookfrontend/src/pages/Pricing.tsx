import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../components/ui/Button'
import { Card } from '../components/ui/Card'
import { useAuth } from '../lib/auth/AuthContext'
import { useCreateCheckout } from '../hooks/useSubscription'

const PLANS = [
  {
    name: 'Free',
    price: '$0',
    description: 'Everything you need to get started with Kidzu AI.',
    features: ['1 child profile', 'Parent dashboard', 'Email support'],
  },
  {
    name: 'Premium',
    price: '$9/mo',
    description: 'For families ready for the full Kidzu AI experience.',
    features: ['Unlimited child profiles', 'Priority support', 'Early access to new features'],
    highlighted: true,
  },
]

export function Pricing() {
  const { isAuthenticated, isLoading } = useAuth()
  const navigate = useNavigate()
  const checkout = useCreateCheckout()
  const [error, setError] = useState<string | null>(null)

  async function handleUpgrade() {
    setError(null)
    if (isLoading) return
    if (!isAuthenticated) {
      navigate('/register')
      return
    }
    try {
      const result = await checkout.mutateAsync()
      window.location.href = result.checkout_url
    } catch {
      setError(
        'Checkout is not available yet — LemonSqueezy has not been configured for this environment.',
      )
    }
  }

  return (
    <div className="mx-auto max-w-5xl flex-1 px-6 py-20">
      <div className="mb-12 text-center">
        <h1 className="text-4xl font-extrabold text-slate-900">Simple, transparent pricing</h1>
        <p className="mt-3 text-lg text-slate-600">Start free. Upgrade whenever you're ready.</p>
      </div>

      <div className="grid gap-6 sm:grid-cols-2">
        {PLANS.map((plan) => (
          <Card
            key={plan.name}
            className={plan.highlighted ? 'border-brand-500 ring-2 ring-brand-100' : ''}
          >
            <h2 className="text-xl font-bold text-slate-900">{plan.name}</h2>
            <p className="mt-1 text-3xl font-extrabold text-slate-900">{plan.price}</p>
            <p className="mt-2 text-sm text-slate-600">{plan.description}</p>
            <ul className="mt-6 space-y-2 text-sm text-slate-700">
              {plan.features.map((feature) => (
                <li key={feature} className="flex items-center gap-2">
                  <span className="text-brand-600">&#10003;</span>
                  {feature}
                </li>
              ))}
            </ul>
            {plan.highlighted ? (
              <Button
                className="mt-8 w-full"
                onClick={handleUpgrade}
                isLoading={checkout.isPending}
              >
                Upgrade to Premium
              </Button>
            ) : (
              <Button
                variant="secondary"
                className="mt-8 w-full"
                onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
              >
                {isAuthenticated ? 'Go to dashboard' : 'Get started free'}
              </Button>
            )}
          </Card>
        ))}
      </div>
      {error && <p className="mt-6 text-center text-sm text-red-600">{error}</p>}
    </div>
  )
}
