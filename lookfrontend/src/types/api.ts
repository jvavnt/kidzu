export interface Parent {
  id: string
  email: string
  full_name: string
  is_active: boolean
  is_verified: boolean
  role: 'parent' | 'admin'
  created_at: string
}

export interface Child {
  id: string
  parent_id: string
  name: string
  date_of_birth: string
  avatar_url: string | null
  created_at: string
  updated_at: string
}

export type SubscriptionStatus =
  | 'free'
  | 'trialing'
  | 'active'
  | 'past_due'
  | 'cancelled'
  | 'expired'

export interface Subscription {
  plan: string
  status: SubscriptionStatus
  current_period_end: string | null
}

export interface AdminParent extends Parent {
  children_count: number
  subscription_status: string
}

export interface AdminParentListResponse {
  total: number
  page: number
  page_size: number
  items: AdminParent[]
}

export interface AdminStats {
  total_parents: number
  verified_parents: number
  total_children: number
  active_subscriptions: number
}

export interface AccessTokenResponse {
  access_token: string
  token_type: string
}

export interface MessageResponse {
  message: string
}

export type HomeworkStatus = 'uploaded' | 'processing' | 'ocr_done' | 'analyzed' | 'failed'

export interface HomeworkFile {
  id: string
  original_filename: string
  mime_type: string
  size_bytes: number
}

export interface HomeworkAnalysis {
  subject: string
  topic: string
  chapter: string | null
  difficulty: string
  estimated_grade: string
  question_type: string
  learning_objectives: string[]
  summary: string | null
}

export interface Homework {
  id: string
  child_id: string
  status: HomeworkStatus
  error_message: string | null
  created_at: string
  files: HomeworkFile[]
  analysis: HomeworkAnalysis | null
}

export interface HomeworkListItem {
  id: string
  child_id: string
  status: HomeworkStatus
  created_at: string
  file_count: number
  subject: string | null
}

export type DifficultyLevel = 'easy' | 'medium' | 'hard'

export interface PracticeQuestion {
  id: string
  homework_id: string
  difficulty: DifficultyLevel
  question_text: string
  hints: string[]
  created_at: string
}

export interface PracticeAttempt {
  id: string
  practice_question_id: string
  answer_text: string
  is_correct: boolean | null
  feedback: string | null
  attempted_at: string
}

export interface LearningProgressItem {
  subject: string
  topic: string
  mastery_score: number
  attempts_count: number
  correct_count: number
  last_practiced_at: string | null
}

export interface LearningReport {
  child_id: string
  total_homework: number
  total_practice_attempts: number
  overall_accuracy: number
  progress: LearningProgressItem[]
}

export type CompanionType =
  | 'robot'
  | 'dragon'
  | 'astronaut'
  | 'pirate'
  | 'scientist'
  | 'wizard'
  | 'talking_cat'
  | 'talking_dog'

export interface CompanionCatalogItem {
  companion_type: CompanionType
  name: string
  avatar: string
  personality: string
  greeting: string
  learning_style: string
  encouragement_style: string
}

export interface ChildCompanion {
  id: string
  child_id: string
  companion_type: CompanionType
  nickname: string | null
  created_at: string
}

export type StoryWorld =
  | 'treasure_hunt'
  | 'space_mission'
  | 'magic_forest'
  | 'time_travel'
  | 'world_explorer'
  | 'robot_factory'
  | 'mystery_quest'

export interface Mission {
  id: string
  story_id: string
  sequence_index: number
  title: string
  mission_text: string
  hint_text: string | null
  mini_challenge: string | null
  reward_text: string | null
  xp_reward: number
  coin_reward: number
}

export interface Story {
  id: string
  homework_id: string
  child_id: string
  world: StoryWorld
  title: string
  narrative: string
  companion_intro: string | null
  created_at: string
  missions: Mission[]
}

export interface StoryListItem {
  id: string
  homework_id: string
  child_id: string
  world: StoryWorld
  title: string
  created_at: string
}

export type MissionStatus = 'locked' | 'active' | 'completed'

export interface MissionProgress {
  id: string
  mission_id: string
  child_id: string
  status: MissionStatus
  answer_text: string | null
  started_at: string
  completed_at: string | null
}

export interface MissionCompleteResponse {
  progress: MissionProgress
  xp_earned: number
  coins_earned: number
  new_achievements: string[]
  next_mission_id: string | null
}

export interface GamificationProfile {
  child_id: string
  total_xp: number
  coins: number
  level: number
  xp_to_next_level: number
  current_world: string | null
  current_streak: number
  longest_streak: number
  achievements_count: number
}

export interface Achievement {
  badge_id: string
  code: string
  name: string
  description: string
  icon: string
  earned: boolean
  earned_at: string | null
}
