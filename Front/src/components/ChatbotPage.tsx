import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Calendar, TrendingUp, AlertCircle, Award, Code2, Clock, Trophy, Zap, Target, AlarmClock, Star, Leaf, BadgeCheck, Rocket } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Card } from './ui/card';
import { Badge } from './ui/badge';

interface Message {
  id: number;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  component?: React.ReactNode;
}

interface AttendanceRecord {
  id: number;
  studentId: string;
  name: string;
  date: string;
  status: '출석' | '지각' | '조퇴' | '결석';
  reason?: string;
}

interface EvaluationRecord {
  id: number;
  studentId: string;
  name: string;
  type: string;
  subject: string;
  score: number;
  maxScore: number;
  result: '합격' | '불합격';
  date: string;
}

interface AlgorithmRecord {
  id: number;
  studentId: string;
  name: string;
  problemTitle: string;
  site: string;
  language: string;
  difficulty: string;
  uploadDate: string;
  problemUrl?: string;
}

interface ScheduleItem {
  id: number;
  studentId: string;
  name: string;
  title: string;
  category: string;
  startDate: string;
  endDate: string;
  reminder: boolean;
  reminderDays?: number;
}

interface UserInfo {
  studentId: string;
  name: string;
  region: string;
  class: string;
  birthdate: string;
  phone: string;
  email: string;
}

interface ChatbotPageProps {
  userInfo: UserInfo;
}

export default function ChatbotPage({ userInfo }: ChatbotPageProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      text: `안녕하세요 ${userInfo.name}님! SSAFY AI 챗봇 비서입니다. 출결, 평가, 알고리즘, 일정 등에 대해 무엇이든 물어보세요!`,
      sender: 'bot',
      timestamp: new Date(),
    },
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [showDashboard, setShowDashboard] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = () => {
    if (!inputMessage.trim()) return;

    // 첫 메시지를 보낼 때 대시보드 숨기기
    if (showDashboard) {
      setShowDashboard(false);
    }

    const userMessage: Message = {
      id: messages.length + 1,
      text: inputMessage,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages([...messages, userMessage]);
    setInputMessage('');

    // Simulate bot response
    setTimeout(() => {
      const botResponse = getBotResponse(inputMessage);
      setMessages((prev) => [...prev, botResponse]);
    }, 1000);
  };

  const getAttendanceStats = () => {
    const savedRecords = localStorage.getItem(`attendance_${userInfo.studentId}`);
    if (!savedRecords) {
      // 초기 데이터 생성 및 저장
      const initialRecords: AttendanceRecord[] = [
        { id: 1, studentId: userInfo.studentId, name: userInfo.name, date: '2025-11-14', status: '출석' },
        { id: 2, studentId: userInfo.studentId, name: userInfo.name, date: '2025-11-13', status: '출석' },
        { id: 3, studentId: userInfo.studentId, name: userInfo.name, date: '2025-11-12', status: '지각', reason: '교통 체증' },
      ];
      localStorage.setItem(`attendance_${userInfo.studentId}`, JSON.stringify(initialRecords));
      return {
        출석: initialRecords.filter((r) => r.status === '출석').length,
        지각: initialRecords.filter((r) => r.status === '지각').length,
        조퇴: initialRecords.filter((r) => r.status === '조퇴').length,
        결석: initialRecords.filter((r) => r.status === '결석').length,
        records: initialRecords.slice(0, 5),
      };
    }
    const records: AttendanceRecord[] = JSON.parse(savedRecords);
    return {
      출석: records.filter((r) => r.status === '출석').length,
      지각: records.filter((r) => r.status === '지각').length,
      조퇴: records.filter((r) => r.status === '조퇴').length,
      결석: records.filter((r) => r.status === '결석').length,
      records: records.slice(0, 5), // 최근 5개만
    };
  };

  const getEvaluationStats = () => {
    const savedRecords = localStorage.getItem(`evaluation_${userInfo.studentId}`);
    if (!savedRecords) {
      // 초기 데이터 생성 및 저장
      const initialRecords: EvaluationRecord[] = [
        { id: 1, studentId: userInfo.studentId, name: userInfo.name, type: '실기평가', subject: 'Java', score: 85, maxScore: 100, result: '합격', date: '2025-11-10' },
        { id: 2, studentId: userInfo.studentId, name: userInfo.name, type: '프로젝트', subject: 'Web 프로젝트', score: 90, maxScore: 100, result: '합격', date: '2025-11-05' },
        { id: 3, studentId: userInfo.studentId, name: userInfo.name, type: '필기시험', subject: 'Algorithm', score: 78, maxScore: 100, result: '합격', date: '2025-10-28' },
      ];
      localStorage.setItem(`evaluation_${userInfo.studentId}`, JSON.stringify(initialRecords));
      const averageScore = Math.round(
        initialRecords.reduce((sum, r) => sum + (r.score / r.maxScore) * 100, 0) / initialRecords.length
      );
      const passRate = Math.round(
        (initialRecords.filter((r) => r.result === '합격').length / initialRecords.length) * 100
      );
      return {
        totalCount: initialRecords.length,
        averageScore,
        passRate,
        records: initialRecords.slice(0, 5),
      };
    }
    const records: EvaluationRecord[] = JSON.parse(savedRecords);
    const averageScore =
      records.length > 0
        ? Math.round(records.reduce((sum, r) => sum + (r.score / r.maxScore) * 100, 0) / records.length)
        : 0;
    const passRate =
      records.length > 0
        ? Math.round((records.filter((r) => r.result === '합격').length / records.length) * 100)
        : 0;

    return {
      totalCount: records.length,
      averageScore,
      passRate,
      records: records.slice(0, 5), // 최근 5개만
    };
  };

  const getAlgorithmStats = () => {
    const savedRecords = localStorage.getItem(`algorithm_${userInfo.studentId}`);
    if (!savedRecords) {
      // 초기 데이터 생성 및 저장
      const initialRecords: AlgorithmRecord[] = [
        {
          id: 1,
          studentId: userInfo.studentId,
          name: userInfo.name,
          problemTitle: '백준 1000번 - A+B',
          site: '백준',
          language: 'Python',
          difficulty: '브론즈5',
          uploadDate: '2025-11-14',
          problemUrl: 'https://www.acmicpc.net/problem/1000',
        },
        {
          id: 2,
          studentId: userInfo.studentId,
          name: userInfo.name,
          problemTitle: '프로그래머스 - 두 개 뽑아서 더하기',
          site: '프로그래머스',
          language: 'Java',
          difficulty: 'Level 1',
          uploadDate: '2025-11-13',
        },
        {
          id: 3,
          studentId: userInfo.studentId,
          name: userInfo.name,
          problemTitle: 'LeetCode - Two Sum',
          site: 'LeetCode',
          language: 'JavaScript',
          difficulty: 'Easy',
          uploadDate: '2025-11-12',
        },
      ];
      localStorage.setItem(`algorithm_${userInfo.studentId}`, JSON.stringify(initialRecords));
      return {
        total: initialRecords.length,
        백준: initialRecords.filter((r) => r.site === '백준').length,
        프로그래머스: initialRecords.filter((r) => r.site === '프로그래머스').length,
        LeetCode: initialRecords.filter((r) => r.site === 'LeetCode').length,
        records: initialRecords.slice(0, 5),
      };
    }
    const records: AlgorithmRecord[] = JSON.parse(savedRecords);
    return {
      total: records.length,
      백준: records.filter((r) => r.site === '백준').length,
      프로그래머스: records.filter((r) => r.site === '프로그래머스').length,
      LeetCode: records.filter((r) => r.site === 'LeetCode').length,
      records: records.slice(0, 5), // 최근 5개만
    };
  };

  const getScheduleStats = () => {
    const savedSchedules = localStorage.getItem(`schedule_${userInfo.studentId}`);
    if (!savedSchedules) {
      // 초기 데이터 생성 및 저장
      const initialSchedules: ScheduleItem[] = [
        {
          id: 1,
          studentId: userInfo.studentId,
          name: userInfo.name,
          title: '관통 프로젝트 제출',
          category: '프로젝트',
          startDate: '2025-11-15',
          endDate: '2025-11-20',
          reminder: true,
          reminderDays: 1,
        },
        {
          id: 2,
          studentId: userInfo.studentId,
          name: userInfo.name,
          title: 'Java 필기시험',
          category: '시험',
          startDate: '2025-11-18',
          endDate: '2025-11-18',
          reminder: true,
          reminderDays: 2,
        },
        {
          id: 3,
          studentId: userInfo.studentId,
          name: userInfo.name,
          title: '알고리즘 스터디',
          category: '스터디',
          startDate: '2025-11-16',
          endDate: '2025-11-16',
          reminder: false,
        },
      ];
      localStorage.setItem(`schedule_${userInfo.studentId}`, JSON.stringify(initialSchedules));
      const getDaysUntil = (date: string) => {
        const today = new Date();
        const targetDate = new Date(date);
        const diffTime = targetDate.getTime() - today.getTime();
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        return diffDays;
      };
      const upcoming = initialSchedules
        .filter((s) => getDaysUntil(s.endDate) >= 0)
        .sort((a, b) => new Date(a.startDate).getTime() - new Date(b.startDate).getTime())
        .slice(0, 3);
      return {
        total: initialSchedules.length,
        upcoming,
        getDaysUntil,
      };
    }
    const schedules: ScheduleItem[] = JSON.parse(savedSchedules);
    const getDaysUntil = (date: string) => {
      const today = new Date();
      const targetDate = new Date(date);
      const diffTime = targetDate.getTime() - today.getTime();
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      return diffDays;
    };

    const upcoming = schedules
      .filter((s) => getDaysUntil(s.endDate) >= 0)
      .sort((a, b) => new Date(a.startDate).getTime() - new Date(b.startDate).getTime())
      .slice(0, 3); // 최근 3개만

    return {
      total: schedules.length,
      upcoming,
      getDaysUntil,
    };
  };

  const AttendanceStatsComponent = () => {
    const stats = getAttendanceStats();
    const totalIssues = stats.지각 + stats.조퇴 + stats.결석;
    const hasViolation = totalIssues >= 3;

    return (
      <div className="space-y-3">
        <div className="grid grid-cols-2 gap-2">
          <div className="bg-green-50 p-3 rounded-lg border border-green-200">
            <div className="text-xs text-green-700 mb-1">출석</div>
            <div className="text-xl text-green-600">{stats.출석}일</div>
          </div>
          <div className="bg-yellow-50 p-3 rounded-lg border border-yellow-200">
            <div className="text-xs text-yellow-700 mb-1">지각</div>
            <div className="text-xl text-yellow-600">{stats.지각}일</div>
          </div>
          <div className="bg-orange-50 p-3 rounded-lg border border-orange-200">
            <div className="text-xs text-orange-700 mb-1">조퇴</div>
            <div className="text-xl text-orange-600">{stats.조퇴}일</div>
          </div>
          <div className="bg-red-50 p-3 rounded-lg border border-red-200">
            <div className="text-xs text-red-700 mb-1">결석</div>
            <div className="text-xl text-red-600">{stats.결석}일</div>
          </div>
        </div>

        <div
          className={`p-3 rounded-lg ${
            hasViolation ? 'bg-red-50 border border-red-200' : 'bg-green-50 border border-green-200'
          }`}
        >
          <div className="flex items-center gap-2 mb-1">
            {hasViolation ? (
              <AlertCircle className="w-4 h-4 text-red-600" />
            ) : (
              <TrendingUp className="w-4 h-4 text-green-600" />
            )}
            <div className={`text-sm ${hasViolation ? 'text-red-700' : 'text-green-700'}`}>
              {hasViolation ? '근태 위반 경고' : '양호'}
            </div>
          </div>
          <div className={`text-xs ${hasViolation ? 'text-red-600' : 'text-green-600'}`}>
            {hasViolation
              ? `지각/조퇴/결석 누적 ${totalIssues}회 (기준: 3회 이상 위반)`
              : '현재 근태 위반 사항이 없습니다'}
          </div>
        </div>

        {stats.records.length > 0 && (
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <div className="flex items-center gap-2 mb-2">
              <Calendar className="w-4 h-4 text-blue-600" />
              <div className="text-xs text-blue-700">최근 출결 기록</div>
            </div>
            <div className="space-y-1">
              {stats.records.map((record) => (
                <div key={record.id} className="flex items-center justify-between text-xs">
                  <span className="text-gray-600">{record.date}</span>
                  <Badge
                    className={
                      record.status === '출석'
                        ? 'bg-green-100 text-green-800'
                        : record.status === '지각'
                        ? 'bg-yellow-100 text-yellow-800'
                        : record.status === '조퇴'
                        ? 'bg-orange-100 text-orange-800'
                        : 'bg-red-100 text-red-800'
                    }
                  >
                    {record.status}
                  </Badge>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  const EvaluationStatsComponent = () => {
    const stats = getEvaluationStats();

    return (
      <div className="space-y-3">
        <div className="grid grid-cols-3 gap-2">
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <div className="text-xs text-blue-700 mb-1">총 평가</div>
            <div className="text-xl text-blue-600">{stats.totalCount}개</div>
          </div>
          <div className="bg-green-50 p-3 rounded-lg border border-green-200">
            <div className="text-xs text-green-700 mb-1">평균 점수</div>
            <div className="text-xl text-green-600">{stats.averageScore}점</div>
          </div>
          <div className="bg-purple-50 p-3 rounded-lg border border-purple-200">
            <div className="text-xs text-purple-700 mb-1">합격률</div>
            <div className="text-xl text-purple-600">{stats.passRate}%</div>
          </div>
        </div>

        {stats.records.length > 0 && (
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <div className="flex items-center gap-2 mb-2">
              <Award className="w-4 h-4 text-blue-600" />
              <div className="text-xs text-blue-700">최근 평가 결과</div>
            </div>
            <div className="space-y-2">
              {stats.records.map((record) => (
                <div key={record.id} className="bg-white p-2 rounded text-xs">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-medium text-gray-800">{record.subject}</span>
                    <Badge
                      className={
                        record.result === '합격'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-800'
                      }
                    >
                      {record.result}
                    </Badge>
                  </div>
                  <div className="flex items-center justify-between text-gray-600">
                    <span>{record.type}</span>
                    <span>
                      {record.score}/{record.maxScore} ({Math.round((record.score / record.maxScore) * 100)}%)
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {stats.totalCount === 0 && (
          <div className="text-center py-4 text-gray-500 text-sm">등록된 평가 결과가 없습니다.</div>
        )}
      </div>
    );
  };

  const AlgorithmStatsComponent = () => {
    const stats = getAlgorithmStats();

    return (
      <div className="space-y-3">
        <div className="grid grid-cols-2 gap-2">
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <div className="text-xs text-blue-700 mb-1">총 풀이</div>
            <div className="text-xl text-blue-600">{stats.total}개</div>
          </div>
          <div className="bg-green-50 p-3 rounded-lg border border-green-200">
            <div className="text-xs text-green-700 mb-1">백준</div>
            <div className="text-xl text-green-600">{stats.백준}개</div>
          </div>
          <div className="bg-purple-50 p-3 rounded-lg border border-purple-200">
            <div className="text-xs text-purple-700 mb-1">프로그래머스</div>
            <div className="text-xl text-purple-600">{stats.프로그래머스}개</div>
          </div>
          <div className="bg-orange-50 p-3 rounded-lg border border-orange-200">
            <div className="text-xs text-orange-700 mb-1">LeetCode</div>
            <div className="text-xl text-orange-600">{stats.LeetCode}개</div>
          </div>
        </div>

        {stats.records.length > 0 && (
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <div className="flex items-center gap-2 mb-2">
              <Code2 className="w-4 h-4 text-blue-600" />
              <div className="text-xs text-blue-700">최근 풀이 기록</div>
            </div>
            <div className="space-y-2">
              {stats.records.map((record) => (
                <div key={record.id} className="bg-white p-2 rounded text-xs">
                  <div className="font-medium text-gray-800 mb-1">{record.problemTitle}</div>
                  <div className="flex items-center justify-between text-gray-600">
                    <span>{record.site}</span>
                    <span>{record.language}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {stats.total === 0 && (
          <div className="text-center py-4 text-gray-500 text-sm">등록된 알고리즘 풀이가 없습니다.</div>
        )}
      </div>
    );
  };

  const ScheduleStatsComponent = () => {
    const stats = getScheduleStats();

    const getCategoryColor = (category: string) => {
      const colors: Record<string, string> = {
        프로젝트: 'bg-blue-100 text-blue-800',
        시험: 'bg-red-100 text-red-800',
        과제: 'bg-green-100 text-green-800',
        스터디: 'bg-purple-100 text-purple-800',
        기타: 'bg-gray-100 text-gray-800',
      };
      return colors[category] || colors['기타'];
    };

    return (
      <div className="space-y-3">
        <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
          <div className="text-xs text-blue-700 mb-1">총 일정</div>
          <div className="text-xl text-blue-600">{stats.total}개</div>
        </div>

        {stats.upcoming.length > 0 ? (
          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
            <div className="flex items-center gap-2 mb-2">
              <Clock className="w-4 h-4 text-blue-600" />
              <div className="text-xs text-blue-700">다가오는 일정</div>
            </div>
            <div className="space-y-2">
              {stats.upcoming.map((schedule) => {
                const daysUntil = stats.getDaysUntil(schedule.endDate);
                return (
                  <div key={schedule.id} className="bg-white p-2 rounded text-xs">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium text-gray-800">{schedule.title}</span>
                      <Badge className={getCategoryColor(schedule.category)}>{schedule.category}</Badge>
                    </div>
                    <div className="flex items-center justify-between text-gray-600">
                      <span>{schedule.endDate}</span>
                      {daysUntil === 0 ? (
                        <span className="text-red-600 font-medium">오늘 마감!</span>
                      ) : daysUntil === 1 ? (
                        <span className="text-orange-600 font-medium">내일 마감</span>
                      ) : (
                        <span className="text-blue-600">{daysUntil}일 남음</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ) : (
          <div className="text-center py-4 text-gray-500 text-sm">다가오는 일정이 없습니다.</div>
        )}
      </div>
    );
  };

  const getBotResponse = (input: string): Message => {
    const lowerInput = input.toLowerCase();

    if (lowerInput.includes('출결') || lowerInput.includes('출석')) {
      return {
        id: messages.length + 2,
        text: `${userInfo.name}님의 출결 현황을 확인했습니다:`,
        sender: 'bot',
        timestamp: new Date(),
        component: <AttendanceStatsComponent />,
      };
    } else if (lowerInput.includes('평가') || lowerInput.includes('시험') || lowerInput.includes('점수')) {
      return {
        id: messages.length + 2,
        text: `${userInfo.name}님의 평가 결과를 확인했습니다:`,
        sender: 'bot',
        timestamp: new Date(),
        component: <EvaluationStatsComponent />,
      };
    } else if (lowerInput.includes('알고리즘') || lowerInput.includes('코딩') || lowerInput.includes('문제')) {
      return {
        id: messages.length + 2,
        text: `${userInfo.name}님의 알고리즘 풀이 현황을 확인했습니다:`,
        sender: 'bot',
        timestamp: new Date(),
        component: <AlgorithmStatsComponent />,
      };
    } else if (lowerInput.includes('일정') || lowerInput.includes('스케줄')) {
      return {
        id: messages.length + 2,
        text: `${userInfo.name}님의 일정을 확인했습니다:`,
        sender: 'bot',
        timestamp: new Date(),
        component: <ScheduleStatsComponent />,
      };
    } else if (lowerInput.includes('안녕') || lowerInput.includes('hello')) {
      return {
        id: messages.length + 2,
        text: '안녕하세요! 무엇을 도와드릴까요?',
        sender: 'bot',
        timestamp: new Date(),
      };
    } else {
      return {
        id: messages.length + 2,
        text: '죄송합니다. 질문을 이해하지 못했습니다. 출결, 평가, 알고리즘, 일정 등에 대해 질문해주세요.',
        sender: 'bot',
        timestamp: new Date(),
      };
    }
  };

  // 칭호 시스템
  const getUserTitle = () => {
    const attendance = getAttendanceStats();
    const evaluation = getEvaluationStats();
    const algorithm = getAlgorithmStats();
    
    const totalRecords = attendance.출석 + attendance.지각 + attendance.조퇴 + attendance.결석;
    const lateRate = totalRecords > 0 ? (attendance.지각 / totalRecords) * 100 : 0;
    const attendanceRate = totalRecords > 0 ? (attendance.출석 / totalRecords) * 100 : 0;
    
    // 지각이 30% 이상이면 지각왕
    if (lateRate >= 30) {
      return {
        title: '지각왕',
        subtitle: `상위 ${Math.round(lateRate)}% 지각 전문가`,
        message: '늦잠의 달인! 하지만 교육생 규정을 잊지 마세요 😅',
        icon: AlarmClock,
        gradient: 'from-yellow-400 to-orange-500',
        bgColor: 'bg-gradient-to-br from-yellow-50 to-orange-50',
      };
    }
    
    // 알고리즘 10개 이상이면 알고리즘 마스터
    if (algorithm.total >= 10) {
      return {
        title: '알고리즘 마스터',
        subtitle: `${algorithm.total}개 문제 정복`,
        message: '당신은 코딩의 달인! 이 기세로 계속 달려보세요 💪',
        icon: Rocket,
        gradient: 'from-purple-400 to-pink-500',
        bgColor: 'bg-gradient-to-br from-purple-50 to-pink-50',
      };
    }
    
    // 평균 점수 90점 이상이면 완벽주의자
    if (evaluation.averageScore >= 90) {
      return {
        title: '완벽주의자',
        subtitle: `평균 ${evaluation.averageScore}점의 고득점자`,
        message: '놀라운 성적! 당신은 SSAFY의 에이스입니다 🏆',
        icon: Star,
        gradient: 'from-yellow-400 to-amber-500',
        bgColor: 'bg-gradient-to-br from-yellow-50 to-amber-50',
      };
    }
    
    // 출석률 95% 이상이면 성실왕
    if (attendanceRate >= 95) {
      return {
        title: '성실왕',
        subtitle: `출석률 ${Math.round(attendanceRate)}%`,
        message: '완벽한 출석! 당신의 성실함이 빛납니다 ✨',
        icon: Trophy,
        gradient: 'from-green-400 to-emerald-500',
        bgColor: 'bg-gradient-to-br from-green-50 to-emerald-50',
      };
    }
    
    // 평가 합격률 100%면 합격 보증수표
    if (evaluation.passRate === 100 && evaluation.totalCount > 0) {
      return {
        title: '합격 보증수표',
        subtitle: '합격률 100%',
        message: '한 번도 떨어진 적 없는 완벽한 기록! 👍',
        icon: BadgeCheck,
        gradient: 'from-blue-400 to-cyan-500',
        bgColor: 'bg-gradient-to-br from-blue-50 to-cyan-50',
      };
    }
    
    // 알고리즘이 적으면 알고리즘 초보
    if (algorithm.total < 5) {
      return {
        title: '알고리즘 새싹',
        subtitle: '아직 시작 단계',
        message: '자, 이제 시작이에요! 조금씩 문제를 풀어보세요 🌱',
        icon: Leaf,
        gradient: 'from-green-300 to-lime-400',
        bgColor: 'bg-gradient-to-br from-green-50 to-lime-50',
      };
    }
    
    // 평균적인 경우
    return {
      title: 'SSAFY 교육생',
      subtitle: '열정으로 가득한',
      message: '꾸준히 성장하고 있어요! 화이팅! 🔥',
      icon: Zap,
      gradient: 'from-blue-400 to-indigo-500',
      bgColor: 'bg-gradient-to-br from-blue-50 to-indigo-50',
    };
  };

  const Dashboard = () => {
    const titleData = getUserTitle();
    const TitleIcon = titleData.icon;
    const attendance = getAttendanceStats();
    const evaluation = getEvaluationStats();
    const algorithm = getAlgorithmStats();
    const schedule = getScheduleStats();

    return (
      <div className="max-w-6xl mx-auto space-y-6 pb-8">
        {/* 칭호 카드 */}
        <Card className={`${titleData.bgColor} border-none shadow-lg overflow-hidden relative`}>
          <div className="absolute top-0 right-0 w-64 h-64 bg-white/10 rounded-full -mr-32 -mt-32"></div>
          <div className="absolute bottom-0 left-0 w-48 h-48 bg-white/10 rounded-full -ml-24 -mb-24"></div>
          
          <div className="relative p-8 text-center">
            <div className={`w-32 h-32 mx-auto mb-6 rounded-full bg-gradient-to-br ${titleData.gradient} flex items-center justify-center shadow-xl`}>
              <TitleIcon className="w-16 h-16 text-white" />
            </div>
            
            <h2 className="text-4xl font-bold text-gray-800 mb-2">{titleData.title}</h2>
            <p className="text-xl text-gray-600 mb-4">{titleData.subtitle}</p>
            <p className="text-gray-700 max-w-md mx-auto">{titleData.message}</p>
          </div>
        </Card>

        {/* 통계 요약 카드들 */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* 출결 */}
          <Card className="p-6 bg-white hover:shadow-lg transition-shadow cursor-pointer">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 rounded-full bg-green-100 flex items-center justify-center">
                <Calendar className="w-6 h-6 text-green-600" />
              </div>
              <Badge className="bg-green-100 text-green-800">출결</Badge>
            </div>
            <div className="text-3xl font-bold text-gray-800 mb-1">{attendance.출석}일</div>
            <p className="text-sm text-gray-600">총 출석 일수</p>
            <div className="mt-4 pt-4 border-t border-gray-100">
              <div className="flex justify-between text-xs text-gray-500">
                <span>지각 {attendance.지각}회</span>
                <span>결석 {attendance.결석}회</span>
              </div>
            </div>
          </Card>

          {/* 평가 */}
          <Card className="p-6 bg-white hover:shadow-lg transition-shadow cursor-pointer">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center">
                <Award className="w-6 h-6 text-blue-600" />
              </div>
              <Badge className="bg-blue-100 text-blue-800">평가</Badge>
            </div>
            <div className="text-3xl font-bold text-gray-800 mb-1">{evaluation.averageScore}점</div>
            <p className="text-sm text-gray-600">평균 점수</p>
            <div className="mt-4 pt-4 border-t border-gray-100">
              <div className="flex justify-between text-xs text-gray-500">
                <span>총 {evaluation.totalCount}개</span>
                <span>합격률 {evaluation.passRate}%</span>
              </div>
            </div>
          </Card>

          {/* 알고리즘 */}
          <Card className="p-6 bg-white hover:shadow-lg transition-shadow cursor-pointer">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 rounded-full bg-purple-100 flex items-center justify-center">
                <Code2 className="w-6 h-6 text-purple-600" />
              </div>
              <Badge className="bg-purple-100 text-purple-800">알고리즘</Badge>
            </div>
            <div className="text-3xl font-bold text-gray-800 mb-1">{algorithm.total}개</div>
            <p className="text-sm text-gray-600">총 풀이 문제</p>
            <div className="mt-4 pt-4 border-t border-gray-100">
              <div className="flex justify-between text-xs text-gray-500">
                <span>백준 {algorithm.백준}개</span>
                <span>프로그래머스 {algorithm.프로그래머스}개</span>
              </div>
            </div>
          </Card>

          {/* 일정 */}
          <Card className="p-6 bg-white hover:shadow-lg transition-shadow cursor-pointer">
            <div className="flex items-center justify-between mb-4">
              <div className="w-12 h-12 rounded-full bg-orange-100 flex items-center justify-center">
                <Clock className="w-6 h-6 text-orange-600" />
              </div>
              <Badge className="bg-orange-100 text-orange-800">일정</Badge>
            </div>
            <div className="text-3xl font-bold text-gray-800 mb-1">{schedule.total}개</div>
            <p className="text-sm text-gray-600">등록된 일정</p>
            <div className="mt-4 pt-4 border-t border-gray-100">
              <div className="flex justify-between text-xs text-gray-500">
                <span>다가오는 {schedule.upcoming.length}개</span>
              </div>
            </div>
          </Card>
        </div>

        {/* 빠른 액션 */}
        <Card className="p-6 bg-white">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">무엇이 궁금하신가요?</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <Button
              variant="outline"
              className="flex flex-col items-center gap-2 h-auto py-4 hover:bg-blue-50 hover:border-blue-300"
              onClick={() => {
                setInputMessage('내 출결 현황 알려줘');
                handleSend();
              }}
            >
              <Calendar className="w-8 h-8 text-blue-600" />
              <span className="text-sm">출결 확인</span>
            </Button>
            <Button
              variant="outline"
              className="flex flex-col items-center gap-2 h-auto py-4 hover:bg-green-50 hover:border-green-300"
              onClick={() => {
                setInputMessage('평가 결과는?');
                handleSend();
              }}
            >
              <Award className="w-8 h-8 text-green-600" />
              <span className="text-sm">평가 결과</span>
            </Button>
            <Button
              variant="outline"
              className="flex flex-col items-center gap-2 h-auto py-4 hover:bg-purple-50 hover:border-purple-300"
              onClick={() => {
                setInputMessage('알고리즘 풀이 현황');
                handleSend();
              }}
            >
              <Code2 className="w-8 h-8 text-purple-600" />
              <span className="text-sm">알고리즘</span>
            </Button>
            <Button
              variant="outline"
              className="flex flex-col items-center gap-2 h-auto py-4 hover:bg-orange-50 hover:border-orange-300"
              onClick={() => {
                setInputMessage('다음 일정은?');
                handleSend();
              }}
            >
              <Clock className="w-8 h-8 text-orange-600" />
              <span className="text-sm">일정 보기</span>
            </Button>
          </div>
        </Card>
      </div>
    );
  };

  return (
    <div className="h-full flex flex-col bg-gradient-to-br from-blue-50 to-white">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 p-4 shadow-sm">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl text-blue-600">AI 챗봇 비서</h1>
            <p className="text-sm text-gray-600">안녕하세요, {userInfo.name}님!</p>
          </div>
          {!showDashboard && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setShowDashboard(true);
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
              className="flex items-center gap-2"
            >
              <Target className="w-4 h-4" />
              대시보드
            </Button>
          )}
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {showDashboard ? (
          <Dashboard />
        ) : (
          <>
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-3 ${message.sender === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
              >
                <div
                  className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                    message.sender === 'user' ? 'bg-blue-600' : 'bg-gray-300'
                  }`}
                >
                  {message.sender === 'user' ? (
                    <User className="w-6 h-6 text-white" />
                  ) : (
                    <Bot className="w-6 h-6 text-gray-700" />
                  )}
                </div>
                <Card
                  className={`max-w-[70%] p-4 ${
                    message.sender === 'user'
                      ? 'bg-blue-600 text-white'
                      : 'bg-white border border-gray-200'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{message.text}</p>
                  {message.component && <div className="mt-3">{message.component}</div>}
                  <p
                    className={`text-xs mt-2 ${
                      message.sender === 'user' ? 'text-blue-100' : 'text-gray-500'
                    }`}
                  >
                    {message.timestamp.toLocaleTimeString('ko-KR', {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </p>
                </Card>
              </div>
            ))}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input */}
      <div className="bg-white border-t border-gray-200 p-4">
        <div className="max-w-4xl mx-auto flex gap-2">
          <Input
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder="메시지를 입력하세요..."
            className="flex-1"
          />
          <Button onClick={handleSend} className="bg-blue-600 hover:bg-blue-700">
            <Send className="h-4 w-4" />
          </Button>
        </div>
        <div className="max-w-4xl mx-auto mt-2">
          <div className="flex flex-wrap gap-2">
            <Button variant="outline" size="sm" onClick={() => setInputMessage('내 출결 현황 알려줘')}>
              출결 현황
            </Button>
            <Button variant="outline" size="sm" onClick={() => setInputMessage('평가 결과는?')}>
              평가 결과
            </Button>
            <Button variant="outline" size="sm" onClick={() => setInputMessage('알고리즘 풀이 현황')}>
              알고리즘
            </Button>
            <Button variant="outline" size="sm" onClick={() => setInputMessage('다음 일정은?')}>
              다음 일정
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}