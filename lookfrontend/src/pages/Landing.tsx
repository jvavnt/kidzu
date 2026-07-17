import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import heroImage from '../assets/hero.png'
import { Button } from '../components/ui/Button'
import { Card } from '../components/ui/Card'

const FEATURES = [
  {
    title: 'Built for parents',
    description: 'Manage every child profile from one simple, secure dashboard.',
  },
  {
    title: 'Safe by design',
    description: 'Verified accounts, role-based access, and encrypted credentials from day one.',
  },
  {
    title: 'Ready to grow',
    description: 'A subscription-ready foundation so premium learning features can ship fast.',
  },
]

export function Landing() {
  return (
    <div className="flex-1">
      <section className="mx-auto flex max-w-6xl flex-col items-center gap-10 px-6 py-20 text-center">
        <motion.h1
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-4xl font-extrabold tracking-tight text-slate-900 sm:text-6xl"
        >
          Learning made joyful for kids.
          <br />
          <span className="text-brand-600">Peace of mind for parents.</span>
        </motion.h1>
        <motion.p
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="max-w-2xl text-lg text-slate-600"
        >
          Kidzu AI is the foundation for a safe, personalized learning platform &mdash; built for
          parents who want a trustworthy home base for their kids' progress.
        </motion.p>
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="flex flex-wrap items-center justify-center gap-4"
        >
          <Link to="/register">
            <Button className="px-6 py-3 text-base">Create a free account</Button>
          </Link>
          <Link to="/pricing">
            <Button variant="secondary" className="px-6 py-3 text-base">
              See pricing
            </Button>
          </Link>
        </motion.div>
        <motion.img
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          src={heroImage}
          alt="Kidzu AI illustration"
          className="mt-8 w-full max-w-3xl rounded-3xl border border-slate-200 shadow-lg"
        />
      </section>

      <section className="mx-auto max-w-6xl px-6 pb-24">
        <div className="grid gap-6 sm:grid-cols-3">
          {FEATURES.map((feature, index) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: index * 0.1 }}
            >
              <Card className="h-full text-left">
                <h3 className="mb-2 text-lg font-semibold text-slate-900">{feature.title}</h3>
                <p className="text-sm text-slate-600">{feature.description}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  )
}
