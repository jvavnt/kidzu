import { Route, Routes } from 'react-router-dom'
import { Navbar } from './components/layout/Navbar'
import { Footer } from './components/layout/Footer'
import { ProtectedRoute } from './components/layout/ProtectedRoute'
import { AdminRoute } from './components/layout/AdminRoute'
import { Landing } from './pages/Landing'
import { Pricing } from './pages/Pricing'
import { Login } from './pages/auth/Login'
import { Register } from './pages/auth/Register'
import { ForgotPassword } from './pages/auth/ForgotPassword'
import { ResetPassword } from './pages/auth/ResetPassword'
import { VerifyEmail } from './pages/auth/VerifyEmail'
import { DashboardHome } from './pages/dashboard/DashboardHome'
import { ChildForm } from './pages/dashboard/ChildForm'
import { CompanionSelect } from './pages/dashboard/CompanionSelect'
import { Achievements } from './pages/dashboard/Achievements'
import { HomeworkUpload } from './pages/homework/HomeworkUpload'
import { HomeworkHistory } from './pages/homework/HomeworkHistory'
import { HomeworkDetail } from './pages/homework/HomeworkDetail'
import { LearningReport } from './pages/homework/LearningReport'
import { StoryView } from './pages/story/StoryView'
import { AdminLayout } from './pages/admin/AdminLayout'
import { AdminStats } from './pages/admin/AdminStats'
import { AdminParents } from './pages/admin/AdminParents'

function App() {
  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Navbar />
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/pricing" element={<Pricing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="/verify-email" element={<VerifyEmail />} />

        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<DashboardHome />} />
          <Route path="/dashboard/children/new" element={<ChildForm />} />
          <Route path="/dashboard/children/:childId/edit" element={<ChildForm />} />
          <Route path="/dashboard/children/:childId/companion" element={<CompanionSelect />} />
          <Route path="/dashboard/children/:childId/achievements" element={<Achievements />} />
          <Route path="/dashboard/homework" element={<HomeworkHistory />} />
          <Route path="/dashboard/homework/upload" element={<HomeworkUpload />} />
          <Route path="/dashboard/homework/:homeworkId" element={<HomeworkDetail />} />
          <Route path="/dashboard/learning-report" element={<LearningReport />} />
          <Route path="/dashboard/story/:storyId" element={<StoryView />} />
        </Route>

        <Route element={<AdminRoute />}>
          <Route path="/admin" element={<AdminLayout />}>
            <Route index element={<AdminStats />} />
            <Route path="parents" element={<AdminParents />} />
          </Route>
        </Route>
      </Routes>
      <Footer />
    </div>
  )
}

export default App
