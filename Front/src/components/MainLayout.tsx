import { useState } from 'react';
import { Menu, LogOut, MessageSquare, User, CheckSquare, FileText, Code, Calendar } from 'lucide-react';
import { Button } from './ui/button';
import ChatbotPage from './ChatbotPage';
import MyPage from './MyPage';
import AttendancePage from './AttendancePage';
import EvaluationPage from './EvaluationPage';
import AlgorithmPage from './AlgorithmPage';
import SchedulePage from './SchedulePage';

interface UserInfo {
  studentId: string;
  name: string;
  region: string;
  class: string;
  birthdate: string;
  phone: string;
  email: string;
}

interface MainLayoutProps {
  onLogout: () => void;
  userInfo: UserInfo | null;
}

type PageType = 'chatbot' | 'mypage' | 'attendance' | 'evaluation' | 'algorithm' | 'schedule';

export default function MainLayout({ onLogout, userInfo }: MainLayoutProps) {
  const [currentPage, setCurrentPage] = useState<PageType>('chatbot');
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const menuItems = [
    { id: 'chatbot' as PageType, icon: MessageSquare, label: 'AI 챗봇' },
    { id: 'mypage' as PageType, icon: User, label: '마이페이지' },
    { id: 'attendance' as PageType, icon: CheckSquare, label: '출결관리' },
    { id: 'evaluation' as PageType, icon: FileText, label: '평가관리' },
    { id: 'algorithm' as PageType, icon: Code, label: '알고리즘관리' },
    { id: 'schedule' as PageType, icon: Calendar, label: '일정관리' },
  ];

  const renderPage = () => {
    if (!userInfo) return null;
    
    switch (currentPage) {
      case 'chatbot':
        return <ChatbotPage userInfo={userInfo} />;
      case 'mypage':
        return <MyPage userInfo={userInfo} />;
      case 'attendance':
        return <AttendancePage userInfo={userInfo} />;
      case 'evaluation':
        return <EvaluationPage userInfo={userInfo} />;
      case 'algorithm':
        return <AlgorithmPage userInfo={userInfo} />;
      case 'schedule':
        return <SchedulePage userInfo={userInfo} />;
      default:
        return <ChatbotPage userInfo={userInfo} />;
    }
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside
        className={`bg-blue-600 text-white transition-all duration-300 flex flex-col ${
          sidebarOpen ? 'w-64' : 'w-0 md:w-16'
        }`}
      >
        <div className="p-4 flex items-center justify-between border-b border-blue-500">
          {sidebarOpen && <span className="text-lg">SSAFY AI 비서</span>}
          <Button
            variant="ghost"
            size="icon"
            className="text-white hover:bg-blue-500"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            <Menu className="h-5 w-5" />
          </Button>
        </div>
        <nav className="flex-1 p-2 space-y-1">
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setCurrentPage(item.id)}
              className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg transition-colors ${
                currentPage === item.id
                  ? 'bg-blue-500 text-white'
                  : 'text-blue-100 hover:bg-blue-500/50'
              }`}
            >
              <item.icon className="h-5 w-5 flex-shrink-0" />
              {sidebarOpen && <span>{item.label}</span>}
            </button>
          ))}
        </nav>
        <div className="p-2 border-t border-blue-500">
          <button
            onClick={onLogout}
            className="w-full flex items-center gap-3 px-3 py-3 rounded-lg text-blue-100 hover:bg-blue-500/50 transition-colors"
          >
            <LogOut className="h-5 w-5 flex-shrink-0" />
            {sidebarOpen && <span>로그아웃</span>}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <div className="h-full">{renderPage()}</div>
      </main>
    </div>
  );
}
