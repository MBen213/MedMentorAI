
import { useEffect, useRef, useState } from 'react'
import {
  Activity, BookOpen, Brain, CheckCircle2, ChevronRight,
  FileText, GraduationCap, Languages,
  LayoutDashboard, Loader2, MessageSquare, Plus,
  Send, Sparkles, UploadCloud, X, Target, ArrowRight,
  Stethoscope, ClipboardList, RotateCcw
} from 'lucide-react'

const API = 'http://127.0.0.1:8000'

type Language = 'English' | 'French' | 'Arabic'
type Lecture = {
  lecture_id: string
  filename: string
  total_pages: number
}
type Question = {
  question: string
  options: string[]
  correct_option: number
  explanation: string
  source_page: number
  difficulty: string
}
type QuizStats = {
  quiz_generation_count: number
  total_questions_generated: number
  completed_attempts: number
  average_score: number
}

const translations = {
  English: {
    dashboard: 'Dashboard', lectures: 'My Lectures', tutor: 'AI Tutor',
    quiz: 'Practice Quiz', welcome: 'Your medical learning journey starts here.',
    overview: 'Learning Overview', uploaded: 'Uploaded Lectures',
    questions: 'Questions Generated', study: 'Study Assistant',
    recent: 'Your Lectures', viewAll: 'View all', upload: 'Upload Lecture',
    uploadHint: 'Upload your medical course PDF to get started.',
    choose: 'Choose PDF file', pages: 'pages', noLectures: 'No lectures yet',
    tutorTitle: 'Ask your AI medical tutor', tutorHint: 'Ask a question about your lecture.',
    ask: 'Ask a question...', send: 'Send', generate: 'Generate Quiz',
    difficulty: 'Difficulty', number: 'Number of questions',
    easy: 'Easy', medium: 'Medium', hard: 'Hard',
    start: 'Start practicing', submit: 'Submit answers',
    next: 'Next question', finish: 'Finish quiz', score: 'Your result',
    retry: 'Try again', source: 'Source page', explanation: 'Explanation',
    loading: 'Please wait...', selectLecture: 'Select a lecture first',
    uploadSuccess: 'Lecture uploaded successfully!',
    correct: 'Correct', incorrect: 'Incorrect',
    question: 'Question', of: 'of', language: 'Language',
    tagline: 'Your intelligent medical learning companion',
    welcomeBack: 'Welcome to MedMentor AI',
    noAnswer: 'Please select an answer.',
    chooseLecture: 'Choose a lecture',
  },
  French: {
    dashboard: 'Tableau de bord', lectures: 'Mes cours', tutor: 'Tuteur IA',
    quiz: 'Quiz', welcome: 'Votre parcours d’apprentissage médical commence ici.',
    overview: 'Vue d’ensemble', uploaded: 'Cours importés',
    questions: 'Questions générées', study: 'Assistant pédagogique',
    recent: 'Vos cours', viewAll: 'Voir tout', upload: 'Importer un cours',
    uploadHint: 'Importez votre cours médical au format PDF.',
    choose: 'Choisir un fichier PDF', pages: 'pages', noLectures: 'Aucun cours pour le moment',
    tutorTitle: 'Posez une question à votre tuteur médical IA',
    tutorHint: 'Posez une question sur votre cours.',
    ask: 'Posez votre question...', send: 'Envoyer',
    generate: 'Générer un quiz', difficulty: 'Difficulté',
    number: 'Nombre de questions', easy: 'Facile', medium: 'Moyen',
    hard: 'Difficile', start: 'Commencer', submit: 'Valider les réponses',
    next: 'Question suivante', finish: 'Terminer le quiz',
    score: 'Votre résultat', retry: 'Réessayer', source: 'Page source',
    explanation: 'Explication', loading: 'Veuillez patienter...',
    selectLecture: 'Sélectionnez d’abord un cours',
    uploadSuccess: 'Cours importé avec succès !', correct: 'Correct',
    incorrect: 'Incorrect', question: 'Question', of: 'sur',
    language: 'Langue', tagline: 'Votre compagnon intelligent d’apprentissage médical',
    welcomeBack: 'Bienvenue sur MedMentor AI',
    noAnswer: 'Veuillez sélectionner une réponse.',
    chooseLecture: 'Choisir un cours',
  },
  Arabic: {
    dashboard: 'الرئيسية', lectures: 'محاضراتي', tutor: 'المعلم الذكي',
    quiz: 'الاختبارات', welcome: 'رحلتك في تعلم الطب تبدأ من هنا.',
    overview: 'نظرة عامة', uploaded: 'المحاضرات المرفوعة',
    questions: 'الأسئلة المُنشأة', study: 'مساعدك الدراسي',
    recent: 'محاضراتك', viewAll: 'عرض الكل', upload: 'رفع محاضرة',
    uploadHint: 'ارفع محاضرة طبية بصيغة PDF للبدء.',
    choose: 'اختر ملف PDF', pages: 'صفحات', noLectures: 'لا توجد محاضرات بعد',
    tutorTitle: 'اسأل معلمك الطبي الذكي',
    tutorHint: 'اطرح سؤالاً حول محاضرتك.',
    ask: 'اكتب سؤالك هنا...', send: 'إرسال',
    generate: 'إنشاء اختبار', difficulty: 'مستوى الصعوبة',
    number: 'عدد الأسئلة', easy: 'سهل', medium: 'متوسط',
    hard: 'صعب', start: 'ابدأ الاختبار', submit: 'تصحيح الإجابات',
    next: 'السؤال التالي', finish: 'إنهاء الاختبار',
    score: 'نتيجتك', retry: 'إعادة المحاولة', source: 'صفحة المصدر',
    explanation: 'التفسير', loading: 'يرجى الانتظار...',
    selectLecture: 'اختر محاضرة أولاً',
    uploadSuccess: 'تم رفع المحاضرة بنجاح!', correct: 'إجابة صحيحة',
    incorrect: 'إجابة خاطئة', question: 'السؤال', of: 'من',
    language: 'اللغة', tagline: 'رفيقك الذكي في تعلم الطب',
    welcomeBack: 'مرحباً بك في MedMentor AI',
    noAnswer: 'يرجى اختيار إجابة.',
    chooseLecture: 'اختر محاضرة',
  },
}

export default function App() {
  const [language, setLanguage] = useState<Language>('English')
  const t = translations[language]
  const rtl = language === 'Arabic'

  const [section, setSection] = useState('dashboard')
  const [lectures, setLectures] = useState<Lecture[]>([])
  const [selectedLecture, setSelectedLecture] = useState('')
  const [uploading, setUploading] = useState(false)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const fileRef = useRef<HTMLInputElement>(null)

  const [question, setQuestion] = useState('')
  const [chat, setChat] = useState<{ role: string; text: string }[]>([])

  const [difficulty, setDifficulty] = useState('Medium')
  const [numQuestions, setNumQuestions] = useState(5)
  const [quiz, setQuiz] = useState<Question[]>([])
  const [answers, setAnswers] = useState<Record<number, number>>({})
  const [submitted, setSubmitted] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const attemptIdRef = useRef<string | null>(null)
  const [quizStats, setQuizStats] = useState<QuizStats>({
    quiz_generation_count: 0,
    total_questions_generated: 0,
    completed_attempts: 0,
    average_score: 0,
  })


  async function refreshQuizStats() {
    const response = await fetch(`${API}/api/quiz/stats`)
    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Failed to load quiz statistics.')
    }

    setQuizStats(data)
  }

  useEffect(() => {
    const timer = window.setTimeout(() => {
      refreshQuizStats().catch(error => {
        console.error('Could not load quiz statistics:', error)
      })
    }, 0)

    return () => window.clearTimeout(timer)
  }, [])

  useEffect(() => {
    let cancelled = false

    async function loadLectures() {
      try {
        const response = await fetch(`${API}/api/lectures`)

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Failed to load lectures.')
        }

        const loadedLectures: Lecture[] = Array.isArray(data.lectures)
          ? data.lectures
          : []

        if (!cancelled) {
          setLectures(loadedLectures)

          setSelectedLecture(current =>
            current && loadedLectures.some(
              lecture => lecture.lecture_id === current
            )
              ? current
              : loadedLectures[0]?.lecture_id || ''
          )
        }
      } catch (error) {
        if (!cancelled) {
          setError(
            error instanceof Error
              ? error.message
              : 'Failed to load lectures.'
          )
        }
      }
    }

    loadLectures()

    return () => {
      cancelled = true
    }
  }, [])



  async function uploadLecture(file?: File) {
    if (!file) return
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please select a PDF file.')
      return
    }

    setUploading(true)
    setError('')
    setMessage('')

    try {
      const form = new FormData()
      form.append('file', file)

      const response = await fetch(`${API}/api/lectures/upload`, {
        method: 'POST',
        body: form,
      })
      const data = await response.json()

      if (!response.ok) throw new Error(data.detail || 'Upload failed.')

      const lecture: Lecture = {
        lecture_id: data.lecture_id,
        filename: data.filename,
        total_pages: data.total_pages,
      }

      setLectures(prev => [...prev, lecture])
      setSelectedLecture(lecture.lecture_id)
      setMessage(t.uploadSuccess)
      setSection('lectures')
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Upload failed.')
    } finally {
      setUploading(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  async function askTutor() {
    if (!selectedLecture) {
      setError(t.selectLecture)
      return
    }
    if (!question.trim()) return

    const currentQuestion = question.trim()
    setChat(prev => [...prev, { role: 'user', text: currentQuestion }])
    setQuestion('')
    setLoading(true)
    setError('')

    try {
      const response = await fetch(`${API}/api/tutor/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          lecture_id: selectedLecture,
          question: currentQuestion,
          language,
        }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Tutor request failed.')

      setChat(prev => [...prev, { role: 'assistant', text: data.answer }])
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Tutor request failed.')
    } finally {
      setLoading(false)
    }
  }

  async function generateQuiz() {
    if (!selectedLecture) {
      setError(t.selectLecture)
      return
    }

    setLoading(true)
    setError('')
    setMessage('')

    try {
      const response = await fetch(`${API}/api/quiz/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          lecture_id: selectedLecture,
          num_questions: numQuestions,
          difficulty,
          language,
        }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Quiz generation failed.')

      setQuiz(data.questions)
      setAnswers({})
      setSubmitted(false)
      attemptIdRef.current = crypto.randomUUID()

      try {
        await refreshQuizStats()
      } catch (statsError) {
        console.error('Could not refresh quiz statistics:', statsError)
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Quiz generation failed.')
    } finally {
      setLoading(false)
    }
  }

  const score = quiz.reduce(
    (total, q, i) => total + (answers[i] === q.correct_option ? 1 : 0), 0
  )

  async function submitQuiz() {
    if (!selectedLecture || quiz.length === 0) return

    setSubmitting(true)
    setError('')

    if (!attemptIdRef.current) {
      attemptIdRef.current = crypto.randomUUID()
    }

    try {
      const response = await fetch(`${API}/api/quiz/results`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          attempt_id: attemptIdRef.current,
          lecture_id: selectedLecture,
          score,
          total_questions: quiz.length,
          difficulty,
          language,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not save quiz result.')
      }

      setSubmitted(true)

      try {
        await refreshQuizStats()
      } catch (statsError) {
        console.error('Could not refresh quiz statistics:', statsError)
      }
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Could not save quiz result.')
    } finally {
      setSubmitting(false)
    }
  }

  function navigate(id: string) {
    setSection(id)
    setError('')
    setMessage('')
  }

  const navItems = [
    { id: 'dashboard', label: t.dashboard, icon: LayoutDashboard },
    { id: 'lectures', label: t.lectures, icon: BookOpen },
    { id: 'tutor', label: t.tutor, icon: MessageSquare },
    { id: 'quiz', label: t.quiz, icon: Brain },
  ]

  return (
    <div dir={rtl ? 'rtl' : 'ltr'} className="min-h-screen bg-[#f5f8fa] text-[#183247]">
      <aside className="fixed inset-y-0 left-0 z-20 hidden w-[250px] flex-col border-r border-slate-200 bg-white px-5 py-7 lg:flex"
        style={rtl ? { left: 'auto', right: 0, borderRight: 0, borderLeft: '1px solid #e2e8f0' } : {}}>
        <div className="mb-10 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#123f50] text-white">
            <Stethoscope size={23} />
          </div>
          <div>
            <h1 className="text-lg font-extrabold tracking-tight">MedMentor<span className="text-[#16a69a]"> AI</span></h1>
            <p className="text-[10px] font-semibold uppercase tracking-[2px] text-slate-400">Medical Learning</p>
          </div>
        </div>

        <p className="mb-3 px-3 text-[10px] font-bold uppercase tracking-[2px] text-slate-400">Workspace</p>
        <nav className="space-y-1">
          {navItems.map(item => {
            const Icon = item.icon
            const active = section === item.id
            return (
              <button key={item.id} onClick={() => navigate(item.id)}
                className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm font-semibold transition ${
                  active ? 'bg-[#e9f5f4] text-[#087e78]' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-800'
                }`}>
                <Icon size={19} />
                {item.label}
                {active && <ChevronRight className="ml-auto" size={16} />}
              </button>
            )
          })}
        </nav>

        <div className="mt-auto rounded-2xl bg-[#123f50] p-4 text-white">
          <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-xl bg-white/10">
            <GraduationCap size={19} />
          </div>
          <p className="text-sm font-bold">Learn smarter.</p>
          <p className="mt-1 text-xs leading-5 text-white/65">Understand your courses, practice and improve every day.</p>
          <button onClick={() => navigate('tutor')} className="mt-4 flex items-center gap-2 text-xs font-bold text-[#73ded0]">
            Meet your tutor <ArrowRight size={14} />
          </button>
        </div>
      </aside>

      <main className="min-h-screen lg:ml-[250px]" style={rtl ? { marginLeft: 0, marginRight: 250 } : {}}>
        <header className="sticky top-0 z-10 flex h-[76px] items-center justify-between border-b border-slate-200/80 bg-white/90 px-5 backdrop-blur-xl md:px-9">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#e9f5f4] text-[#087e78] lg:hidden">
              <Stethoscope size={19} />
            </div>
            <div>
              <p className="text-sm font-bold text-slate-800">{t.welcomeBack}</p>
              <p className="hidden text-xs text-slate-400 sm:block">{t.tagline}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2">
              <Languages size={15} className="text-[#0b8e85]" />
              <select value={language} onChange={e => setLanguage(e.target.value as Language)}
                className="w-[82px] bg-transparent text-xs font-semibold outline-none">
                <option value="English">English</option>
                <option value="French">Français</option>
                <option value="Arabic">العربية</option>
              </select>
            </div>
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#d9eeeb] text-xs font-extrabold text-[#087e78]">
              MM
            </div>
          </div>
        </header>

        <div className="mx-auto max-w-[1250px] px-5 py-8 md:px-9">
          {error && (
            <div className="mb-5 flex items-center justify-between rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
              <button onClick={() => setError('')}><X size={16} /></button>
            </div>
          )}
          {message && (
            <div className="mb-5 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
              <CheckCircle2 size={17} /> {message}
            </div>
          )}

          {section === 'dashboard' && (
            <>
              <div className="mb-8 overflow-hidden rounded-3xl bg-[#123f50] p-7 text-white md:p-10">
                <div className="max-w-2xl">
                  <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1.5 text-xs font-semibold text-[#a9e8df]">
                    <Sparkles size={14} /> Your AI-powered study space
                  </div>
                  <h2 className="text-3xl font-extrabold leading-tight md:text-4xl">{t.welcome}</h2>
                  <p className="mt-3 max-w-lg text-sm leading-6 text-white/65">{t.tagline}. Upload your lectures and turn them into a smarter learning experience.</p>
                  <button onClick={() => fileRef.current?.click()}
                    className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#35c3b1] px-5 py-3 text-sm font-bold text-[#103b43] transition hover:bg-[#55d4c3]">
                    <Plus size={17} /> {t.upload}
                  </button>
                </div>
                <input ref={fileRef} type="file" accept=".pdf,application/pdf" className="hidden"
                  onChange={e => uploadLecture(e.target.files?.[0])} />
              </div>

              <div className="mb-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {[
                  { label: t.uploaded, value: lectures.length, icon: FileText, color: 'bg-blue-50 text-blue-600' },
                  { label: t.questions, value: quizStats.total_questions_generated, icon: Brain, color: 'bg-purple-50 text-purple-600' },
                  { label: t.study, value: 'AI', icon: Activity, color: 'bg-emerald-50 text-emerald-600' },
                ].map(item => {
                  const Icon = item.icon
                  return (
                    <div key={item.label} className="rounded-2xl border border-slate-200/80 bg-white p-5">
                      <div className="flex items-center justify-between">
                        <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${item.color}`}><Icon size={20} /></div>
                        <span className="text-2xl font-extrabold">{item.value}</span>
                      </div>
                      <p className="mt-4 text-sm font-semibold text-slate-500">{item.label}</p>
                    </div>
                  )
                })}
              </div>

              <div className="grid gap-5 xl:grid-cols-[1.4fr_1fr]">
                <section className="rounded-2xl border border-slate-200/80 bg-white p-6">
                  <div className="mb-5 flex items-center justify-between">
                    <h3 className="font-extrabold">{t.recent}</h3>
                    <button onClick={() => navigate('lectures')} className="text-xs font-bold text-[#078b82]">{t.viewAll}</button>
                  </div>
                  {lectures.length === 0 ? (
                    <div className="rounded-xl border border-dashed border-slate-200 py-10 text-center">
                      <BookOpen className="mx-auto mb-3 text-slate-300" size={30} />
                      <p className="text-sm font-semibold text-slate-500">{t.noLectures}</p>
                      <p className="mt-1 text-xs text-slate-400">{t.uploadHint}</p>
                    </div>
                  ) : lectures.slice(-4).reverse().map(l => (
                    <button key={l.lecture_id} onClick={() => { setSelectedLecture(l.lecture_id); navigate('tutor') }}
                      className="mb-2 flex w-full items-center gap-3 rounded-xl p-3 text-left hover:bg-slate-50">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-red-50 text-red-500"><FileText size={19} /></div>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-bold">{l.filename}</p>
                        <p className="mt-1 text-xs text-slate-400">{l.total_pages} {t.pages}</p>
                      </div>
                      <ChevronRight size={17} className="text-slate-300" />
                    </button>
                  ))}
                </section>

                <section className="rounded-2xl border border-slate-200/80 bg-white p-6">
                  <h3 className="mb-5 font-extrabold">{t.study}</h3>
                  <div className="space-y-3">
                    <button onClick={() => navigate('tutor')} className="flex w-full items-center gap-3 rounded-xl bg-[#f1f8f7] p-4 text-left hover:bg-[#e5f3f1]">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white text-[#078b82]"><MessageSquare size={19} /></div>
                      <div className="flex-1"><p className="text-sm font-bold">{t.tutor}</p><p className="mt-1 text-xs text-slate-500">{t.tutorHint}</p></div>
                      <ChevronRight size={17} />
                    </button>
                    <button onClick={() => navigate('quiz')} className="flex w-full items-center gap-3 rounded-xl bg-[#f7f4fc] p-4 text-left hover:bg-[#f0eafa]">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white text-purple-600"><Brain size={19} /></div>
                      <div className="flex-1"><p className="text-sm font-bold">{t.quiz}</p><p className="mt-1 text-xs text-slate-500">{t.generate}</p></div>
                      <ChevronRight size={17} />
                    </button>
                  </div>
                </section>
              </div>
            </>
          )}

          {section === 'lectures' && (
            <>
              <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
                <div><p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#078b82]">Library</p><h2 className="text-2xl font-extrabold">{t.lectures}</h2><p className="mt-2 text-sm text-slate-500">{t.uploadHint}</p></div>
                <button onClick={() => fileRef.current?.click()} disabled={uploading}
                  className="flex items-center gap-2 rounded-xl bg-[#123f50] px-4 py-3 text-sm font-bold text-white hover:bg-[#1b5667] disabled:opacity-60">
                  {uploading ? <Loader2 className="animate-spin" size={17} /> : <UploadCloud size={17} />}
                  {t.upload}
                </button>
                <input ref={fileRef} type="file" accept=".pdf,application/pdf" className="hidden" onChange={e => uploadLecture(e.target.files?.[0])} />
              </div>
              {lectures.length === 0 ? (
                <div className="rounded-2xl border border-dashed border-slate-300 bg-white py-16 text-center">
                  <UploadCloud className="mx-auto mb-4 text-slate-300" size={40} />
                  <p className="font-bold">{t.noLectures}</p><p className="mt-2 text-sm text-slate-400">{t.uploadHint}</p>
                </div>
              ) : (
                <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                  {lectures.map(l => (
                    <div key={l.lecture_id} className="rounded-2xl border border-slate-200 bg-white p-5">
                      <div className="mb-4 flex items-center justify-between">
                        <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-red-50 text-red-500"><FileText size={22} /></div>
                        <span className="rounded-lg bg-emerald-50 px-2 py-1 text-[10px] font-bold text-emerald-700">Processed</span>
                      </div>
                      <p className="truncate font-bold" title={l.filename}>{l.filename}</p>
                      <p className="mt-2 text-xs text-slate-400">{l.total_pages} {t.pages}</p>
                      <button onClick={() => { setSelectedLecture(l.lecture_id); navigate('tutor') }}
                        className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-[#eaf5f3] py-2.5 text-xs font-bold text-[#087e78]">
                        {t.tutor} <ChevronRight size={15} />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}

          {section === 'tutor' && (
            <div className="mx-auto max-w-4xl">
              <div className="mb-6">
                <p className="mb-2 text-xs font-bold uppercase tracking-widest text-[#078b82]">AI Assistant</p>
                <h2 className="text-2xl font-extrabold">{t.tutorTitle}</h2>
                <p className="mt-2 text-sm text-slate-500">{t.tutorHint}</p>
              </div>
              <div className="mb-4 rounded-2xl border border-slate-200 bg-white p-4">
                <label className="mb-2 block text-xs font-bold text-slate-500">{t.chooseLecture}</label>
                <select value={selectedLecture} onChange={e => setSelectedLecture(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none focus:border-[#18a99b]">
                  <option value="">{t.chooseLecture}</option>
                  {lectures.map(l => <option key={l.lecture_id} value={l.lecture_id}>{l.filename}</option>)}
                </select>
              </div>
              <div className="flex min-h-[380px] flex-col rounded-2xl border border-slate-200 bg-white p-5">
                <div className="mb-4 flex items-center gap-3 border-b border-slate-100 pb-4">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#e8f5f3] text-[#078b82]"><Sparkles size={20} /></div>
                  <div><p className="text-sm font-bold">MedMentor AI</p><p className="text-xs text-emerald-600">Lecture-grounded assistant</p></div>
                </div>
                <div className="flex-1 space-y-4 overflow-y-auto py-2">
                  {chat.length === 0 && <div className="py-16 text-center"><Brain className="mx-auto mb-3 text-slate-300" size={34} /><p className="text-sm font-semibold text-slate-500">{t.tutorHint}</p></div>}
                  {chat.map((item, i) => (
                    <div key={i} className={`flex ${item.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                      <div className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-7 ${item.role === 'user' ? 'bg-[#123f50] text-white' : 'bg-slate-100 text-slate-700'}`}>{item.text}</div>
                    </div>
                  ))}
                  {loading && <div className="flex items-center gap-2 text-xs text-slate-400"><Loader2 className="animate-spin" size={15} /> {t.loading}</div>}
                </div>
                <div className="mt-4 flex gap-2 border-t border-slate-100 pt-4">
                  <input value={question} onChange={e => setQuestion(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && askTutor()}
                    placeholder={t.ask} className="min-w-0 flex-1 rounded-xl bg-slate-50 px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-[#b6e6df]" />
                  <button onClick={askTutor} disabled={loading || !question.trim()} className="flex items-center gap-2 rounded-xl bg-[#123f50] px-4 text-sm font-bold text-white disabled:opacity-50"><Send size={16} /><span className="hidden sm:inline">{t.send}</span></button>
                </div>
              </div>
              <p className="mt-3 text-xs leading-5 text-slate-400">MedMentor AI is an educational assistant. Verify important medical information with trusted references and your instructors.</p>
            </div>
          )}

          {section === 'quiz' && (
            <div className="mx-auto max-w-4xl">
              <div className="mb-6">
                <p className="mb-2 text-xs font-bold uppercase tracking-widest text-purple-600">Knowledge check</p>
                <h2 className="text-2xl font-extrabold">{t.quiz}</h2>
                <p className="mt-2 text-sm text-slate-500">Practice with questions generated from your lecture.</p>
              </div>

              <div className="mb-5 grid gap-3 rounded-2xl border border-slate-200 bg-white p-5 md:grid-cols-3">
                <div className="md:col-span-3">
                  <label className="mb-2 block text-xs font-bold text-slate-500">{t.chooseLecture}</label>
                  <select value={selectedLecture} onChange={e => setSelectedLecture(e.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none">
                    <option value="">{t.chooseLecture}</option>
                    {lectures.map(l => <option key={l.lecture_id} value={l.lecture_id}>{l.filename}</option>)}
                  </select>
                </div>
                <div><label className="mb-2 block text-xs font-bold text-slate-500">{t.number}</label><select value={numQuestions} onChange={e => setNumQuestions(Number(e.target.value))} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm"><option value={3}>3</option><option value={5}>5</option><option value={10}>10</option></select></div>
                <div><label className="mb-2 block text-xs font-bold text-slate-500">{t.difficulty}</label><select value={difficulty} onChange={e => setDifficulty(e.target.value)} className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm"><option value="Easy">{t.easy}</option><option value="Medium">{t.medium}</option><option value="Hard">{t.hard}</option></select></div>
                <div className="flex items-end"><button onClick={generateQuiz} disabled={loading} className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#123f50] px-4 py-3 text-sm font-bold text-white hover:bg-[#1b5667] disabled:opacity-50">{loading ? <Loader2 className="animate-spin" size={17} /> : <Sparkles size={17} />}{t.generate}</button></div>
              </div>

              {quiz.length > 0 && (
                <div className="space-y-4">
                  {!submitted && <div className="flex items-center justify-between text-xs font-semibold text-slate-500"><span>{quiz.length} questions</span><span>{Object.keys(answers).length} / {quiz.length} answered</span></div>}
                  {submitted && (
                    <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-6 text-center">
                      <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-white text-emerald-600"><Target size={27} /></div>
                      <p className="text-sm font-semibold text-emerald-800">{t.score}</p>
                      <p className="mt-1 text-4xl font-extrabold text-emerald-900">{score}<span className="text-xl text-emerald-600"> / {quiz.length}</span></p>
                      <p className="mt-2 text-xs text-emerald-700">{Math.round(score / quiz.length * 100)}%</p>
                    </div>
                  )}
                  

                  {submitted && (() => {
                    const missed = quiz
                      .map((q, i) => ({ ...q, index: i }))
                      .filter(q => answers[q.index] !== q.correct_option)

                    const correctCount = quiz.length - missed.length

                    const labels = {
                      English: {
                        title: 'Performance Insights',
                        strengths: 'Strengths',
                        correct: 'Correct answers',
                        review: 'Needs Review',
                        recommendation: 'Study Recommendations',
                        recommendationText: 'Review the following questions and revisit their cited source pages.',
                        noMisses: 'Excellent! You answered every question correctly.',
                        page: 'Source page',
                        question: 'Question'
                      },
                      French: {
                        title: 'Analyse des performances',
                        strengths: 'Points forts',
                        correct: 'Réponses correctes',
                        review: 'À réviser',
                        recommendation: 'Recommandations de révision',
                        recommendationText: 'Révisez les questions suivantes et consultez les pages sources indiquées.',
                        noMisses: 'Excellent ! Toutes vos réponses sont correctes.',
                        page: 'Page source',
                        question: 'Question'
                      },
                      Arabic: {
                        title: '\u062a\u062d\u0644\u064a\u0644 \u0627\u0644\u0623\u062f\u0627\u0621',
                        strengths: '\u0646\u0642\u0627\u0637 \u0627\u0644\u0642\u0648\u0629',
                        correct: '\u0627\u0644\u0625\u062c\u0627\u0628\u0627\u062a \u0627\u0644\u0635\u062d\u064a\u062d\u0629',
                        review: '\u0646\u0642\u0627\u0637 \u062a\u062d\u062a\u0627\u062c \u0625\u0644\u0649 \u0645\u0631\u0627\u062c\u0639\u0629',
                        recommendation: '\u062a\u0648\u0635\u064a\u0627\u062a \u0627\u0644\u0645\u0631\u0627\u062c\u0639\u0629',
                        recommendationText: '\u0631\u0627\u062c\u0639 \u0627\u0644\u0623\u0633\u0626\u0644\u0629 \u0627\u0644\u062a\u0627\u0644\u064a\u0629 \u0648\u0627\u0639\u062f \u0642\u0631\u0627\u0621\u0629 \u0635\u0641\u062d\u0627\u062a \u0627\u0644\u0645\u0635\u062f\u0631 \u0627\u0644\u0645\u0634\u0627\u0631 \u0625\u0644\u064a\u0647\u0627.',
                        noMisses: '\u0645\u0645\u062a\u0627\u0632! \u0623\u062c\u0628\u062a \u0639\u0646 \u062c\u0645\u064a\u0639 \u0627\u0644\u0623\u0633\u0626\u0644\u0629 \u0628\u0634\u0643\u0644 \u0635\u062d\u064a\u062d.',
                        page: '\u0635\u0641\u062d\u0629 \u0627\u0644\u0645\u0635\u062f\u0631',
                        question: '\u0627\u0644\u0633\u0624\u0627\u0644'
                      }
                    }[language]

                    return (
                      <section className="rounded-2xl border border-slate-200 bg-white p-5 md:p-6 space-y-5">
                        <h3 className="flex items-center gap-2 text-lg font-extrabold text-[#123f50]">
                          <Activity size={20} />
                          {labels.title}
                        </h3>

                        <div className="grid grid-cols-2 gap-3">
                          <div className="rounded-xl bg-emerald-50 p-4">
                            <p className="text-xs font-semibold text-emerald-700">{labels.strengths}</p>
                            <p className="mt-2 text-2xl font-extrabold text-emerald-800">{correctCount} / {quiz.length}</p>
                            <p className="mt-1 text-xs text-emerald-700">{labels.correct}</p>
                          </div>
                          <div className="rounded-xl bg-amber-50 p-4">
                            <p className="text-xs font-semibold text-amber-700">{labels.review}</p>
                            <p className="mt-2 text-2xl font-extrabold text-amber-800">{missed.length}</p>
                            <p className="mt-1 text-xs text-amber-700">{labels.question}</p>
                          </div>
                        </div>

                        {missed.length > 0 ? (
                          <>
                            <div>
                              <h4 className="mb-3 text-sm font-bold text-slate-800">{labels.review}</h4>
                              <div className="space-y-2">
                                {missed.map(q => (
                                  <div key={q.index} className="rounded-xl border border-amber-200 bg-amber-50/50 p-3">
                                    <p className="text-sm font-semibold text-slate-800">
                                      {labels.question} {q.index + 1}: {q.question}
                                    </p>
                                    <p className="mt-2 text-xs font-semibold text-amber-700">
                                      {labels.page}: {q.source_page}
                                    </p>
                                  </div>
                                ))}
                              </div>
                            </div>

                            <div className="rounded-xl bg-[#edf6f5] p-4">
                              <h4 className="mb-2 text-sm font-bold text-[#087e78]">{labels.recommendation}</h4>
                              <p className="text-sm leading-6 text-slate-700">{labels.recommendationText}</p>
                              <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-700">
                                {[...new Set(missed.map(q => q.source_page))].map(page => (
                                  <li key={page}>{labels.page}: {page}</li>
                                ))}
                              </ul>
                            </div>
                          </>
                        ) : (
                          <p className="rounded-xl bg-emerald-50 p-4 text-sm font-medium text-emerald-800">
                            {labels.noMisses}
                          </p>
                        )}
                      </section>
                    )
                  })()}

                  {quiz.map((q, i) => (
                    <div key={i} className="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
                      <div className="mb-4 flex items-center justify-between gap-3">
                        <span className="rounded-lg bg-[#edf6f5] px-3 py-1.5 text-xs font-bold text-[#087e78]">{t.question} {i + 1} {t.of} {quiz.length}</span>
                        <span className="text-xs text-slate-400">{t.source}: {q.source_page}</span>
                      </div>
                      <h3 className="mb-5 text-base font-bold leading-7">{q.question}</h3>
                      <div className="space-y-2">
                        {q.options.map((option, j) => {
                          const chosen = answers[i] === j
                          const isCorrect = q.correct_option === j
                          let style = chosen ? 'border-[#0c9288] bg-[#eff9f7]' : 'border-slate-200 hover:border-slate-300'
                          if (submitted && isCorrect) style = 'border-emerald-400 bg-emerald-50'
                          if (submitted && chosen && !isCorrect) style = 'border-red-300 bg-red-50'
                          return (
                            <button key={j} disabled={submitted} onClick={() => setAnswers(prev => ({ ...prev, [i]: j }))}
                              className={`flex w-full items-center gap-3 rounded-xl border p-3 text-left text-sm transition ${style} disabled:cursor-default`}>
                              <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-xs font-bold text-slate-500">{String.fromCharCode(65 + j)}</span>
                              <span className="flex-1">{option}</span>
                              {submitted && isCorrect && <CheckCircle2 size={18} className="text-emerald-600" />}
                              {submitted && chosen && !isCorrect && <X size={18} className="text-red-500" />}
                            </button>
                          )
                        })}
                      </div>
                      {submitted && (
                        <div className="mt-4 rounded-xl bg-slate-50 p-4">
                          <p className={`mb-2 text-xs font-bold ${answers[i] === q.correct_option ? 'text-emerald-700' : 'text-red-600'}`}>{answers[i] === q.correct_option ? t.correct : t.incorrect}</p>
                          <p className="text-sm leading-6 text-slate-600">{q.explanation}</p>
                          <p className="mt-2 text-xs font-semibold text-slate-400">{t.source}: {q.source_page}</p>
                        </div>
                      )}
                    </div>
                  ))}
                  {!submitted ? (
                    <button onClick={submitQuiz} disabled={submitting || Object.keys(answers).length !== quiz.length}
                      className="w-full rounded-xl bg-[#123f50] py-4 text-sm font-bold text-white disabled:cursor-not-allowed disabled:opacity-40">{submitting ? t.loading : t.submit}</button>
                  ) : (
                    <button onClick={() => { setQuiz([]); setAnswers({}); setSubmitted(false); attemptIdRef.current = null }}
                      className="flex w-full items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white py-4 text-sm font-bold text-slate-700"><RotateCcw size={16} /> {t.retry}</button>
                  )}
                </div>
              )}
              {quiz.length === 0 && <div className="rounded-2xl border border-dashed border-slate-300 bg-white py-14 text-center"><ClipboardList className="mx-auto mb-3 text-slate-300" size={36} /><p className="text-sm font-semibold text-slate-500">{t.generate}</p><p className="mt-2 text-xs text-slate-400">{t.selectLecture}</p></div>}
            </div>
          )}
        </div>

        <footer className="border-t border-slate-200 bg-white px-6 py-5 text-center text-[11px] text-slate-400">
          © 2026 MedMentor AI · Built for medical education
        </footer>
      </main>

      <nav className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-4 border-t border-slate-200 bg-white px-2 py-2 lg:hidden">
        {navItems.map(item => {
          const Icon = item.icon
          const active = section === item.id
          return <button key={item.id} onClick={() => navigate(item.id)} className={`flex flex-col items-center gap-1 py-1 text-[10px] font-semibold ${active ? 'text-[#078b82]' : 'text-slate-400'}`}><Icon size={19} />{item.label}</button>
        })}
      </nav>
    </div>
  )
}
