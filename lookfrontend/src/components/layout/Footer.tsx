export function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-2 px-6 py-8 text-sm text-slate-500 sm:flex-row">
        <p>&copy; {new Date().getFullYear()} Kidzu AI. All rights reserved.</p>
        <p>Made for curious kids and their parents.</p>
      </div>
    </footer>
  )
}
