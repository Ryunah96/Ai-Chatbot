import { useState } from 'react';
import { Plus, Calendar as CalendarIcon, Clock, Bell } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Badge } from './ui/badge';
import { Switch } from './ui/switch';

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

interface SchedulePageProps {
  userInfo: UserInfo;
}

export default function SchedulePage({ userInfo }: SchedulePageProps) {
  // localStorage에서 일정 불러오기
  const loadSchedules = (): ScheduleItem[] => {
    const savedSchedules = localStorage.getItem(`schedule_${userInfo.studentId}`);
    if (savedSchedules) {
      return JSON.parse(savedSchedules);
    }
    // 초기 데이터 생성 및 저장
    const initialSchedules = [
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
    return initialSchedules;
  };

  const [schedules, setSchedules] = useState<ScheduleItem[]>(loadSchedules());

  const [newSchedule, setNewSchedule] = useState({
    title: '',
    category: '',
    startDate: '',
    endDate: '',
    reminder: false,
    reminderDays: '1',
  });

  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);

  const handleAddSchedule = () => {
    const schedule: ScheduleItem = {
      id: schedules.length + 1,
      studentId: userInfo.studentId,
      name: userInfo.name,
      title: newSchedule.title,
      category: newSchedule.category,
      startDate: newSchedule.startDate,
      endDate: newSchedule.endDate,
      reminder: newSchedule.reminder,
      reminderDays: newSchedule.reminder ? parseInt(newSchedule.reminderDays) : undefined,
    };
    const updatedSchedules = [...schedules, schedule];
    setSchedules(updatedSchedules);
    // localStorage에 저장
    localStorage.setItem(`schedule_${userInfo.studentId}`, JSON.stringify(updatedSchedules));
    setNewSchedule({
      title: '',
      category: '',
      startDate: '',
      endDate: '',
      reminder: false,
      reminderDays: '1',
    });
  };

  const getCategoryColor = (category: string) => {
    const colors: Record<string, string> = {
      '프로젝트': 'bg-blue-100 text-blue-800',
      '시험': 'bg-red-100 text-red-800',
      '과제': 'bg-green-100 text-green-800',
      '스터디': 'bg-purple-100 text-purple-800',
      '기타': 'bg-gray-100 text-gray-800',
    };
    return colors[category] || colors['기타'];
  };

  const getDaysUntil = (date: string) => {
    const today = new Date();
    const targetDate = new Date(date);
    const diffTime = targetDate.getTime() - today.getTime();
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  const upcomingSchedules = schedules
    .filter((s) => getDaysUntil(s.endDate) >= 0)
    .sort((a, b) => new Date(a.startDate).getTime() - new Date(b.startDate).getTime());

  const pastSchedules = schedules
    .filter((s) => getDaysUntil(s.endDate) < 0)
    .sort((a, b) => new Date(b.startDate).getTime() - new Date(a.startDate).getTime());

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-white p-6">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl text-blue-600">일정 관리</h1>
          <Dialog>
            <DialogTrigger asChild>
              <Button className="bg-blue-600 hover:bg-blue-700">
                <Plus className="w-4 h-4 mr-2" />
                일정 등록
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>일정 등록</DialogTitle>
                <DialogDescription>새로운 일정을 추가하세요</DialogDescription>
              </DialogHeader>
              <div className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label>제목</Label>
                  <Input
                    placeholder="일정 제목을 입력하세요"
                    value={newSchedule.title}
                    onChange={(e) => setNewSchedule({ ...newSchedule, title: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>카테고리</Label>
                  <Select
                    value={newSchedule.category}
                    onValueChange={(value) => setNewSchedule({ ...newSchedule, category: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="선택하세요" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="프로젝트">프로젝트</SelectItem>
                      <SelectItem value="시험">시험</SelectItem>
                      <SelectItem value="과제">과제</SelectItem>
                      <SelectItem value="스터디">스터디</SelectItem>
                      <SelectItem value="기타">기타</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>시작 날짜</Label>
                    <Input
                      type="date"
                      value={newSchedule.startDate}
                      onChange={(e) =>
                        setNewSchedule({ ...newSchedule, startDate: e.target.value })
                      }
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>마감 날짜</Label>
                    <Input
                      type="date"
                      value={newSchedule.endDate}
                      onChange={(e) => setNewSchedule({ ...newSchedule, endDate: e.target.value })}
                    />
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <Label htmlFor="reminder">리마인더 설정</Label>
                  <Switch
                    id="reminder"
                    checked={newSchedule.reminder}
                    onCheckedChange={(checked) =>
                      setNewSchedule({ ...newSchedule, reminder: checked })
                    }
                  />
                </div>
                {newSchedule.reminder && (
                  <div className="space-y-2">
                    <Label>리마인더 (며칠 전)</Label>
                    <Select
                      value={newSchedule.reminderDays}
                      onValueChange={(value) =>
                        setNewSchedule({ ...newSchedule, reminderDays: value })
                      }
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="1">1일 전</SelectItem>
                        <SelectItem value="2">2일 전</SelectItem>
                        <SelectItem value="3">3일 전</SelectItem>
                        <SelectItem value="7">7일 전</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                )}
                <Button
                  className="w-full bg-blue-600 hover:bg-blue-700"
                  onClick={handleAddSchedule}
                  disabled={
                    !newSchedule.title ||
                    !newSchedule.category ||
                    !newSchedule.startDate ||
                    !newSchedule.endDate
                  }
                >
                  등록
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">총 일정</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-blue-600">{schedules.length}개</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">진행 중</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-green-600">{upcomingSchedules.length}개</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">완료</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-gray-600">{pastSchedules.length}개</p>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CalendarIcon className="w-5 h-5 text-blue-600" />
                진행 중인 일정
              </CardTitle>
              <CardDescription>학번: {userInfo.studentId} | 이름: {userInfo.name}</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {upcomingSchedules.length === 0 ? (
                  <p className="text-gray-500 text-center py-8">진행 중인 일정이 없습니다.</p>
                ) : (
                  upcomingSchedules.map((schedule) => {
                    const daysUntil = getDaysUntil(schedule.endDate);
                    return (
                      <Card key={schedule.id} className="border-l-4 border-l-blue-600">
                        <CardContent className="pt-4">
                          <div className="flex justify-between items-start mb-2">
                            <h3 className="font-medium">{schedule.title}</h3>
                            <Badge className={getCategoryColor(schedule.category)}>
                              {schedule.category}
                            </Badge>
                          </div>
                          <div className="flex items-center gap-4 text-sm text-gray-600 mb-2">
                            <span className="flex items-center gap-1">
                              <CalendarIcon className="w-4 h-4" />
                              {schedule.startDate} ~ {schedule.endDate}
                            </span>
                          </div>
                          <div className="flex items-center justify-between text-sm">
                            {daysUntil === 0 ? (
                              <span className="text-red-600 font-medium">오늘 마감!</span>
                            ) : daysUntil === 1 ? (
                              <span className="text-orange-600 font-medium">내일 마감</span>
                            ) : (
                              <span className="text-blue-600">{daysUntil}일 남음</span>
                            )}
                            {schedule.reminder && (
                              <span className="flex items-center gap-1 text-gray-500">
                                <Bell className="w-4 h-4" />
                                {schedule.reminderDays}일 전 알림
                              </span>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    );
                  })
                )}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Clock className="w-5 h-5 text-gray-600" />
                완료된 일정
              </CardTitle>
              <CardDescription>학번: {userInfo.studentId} | 이름: {userInfo.name}</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {pastSchedules.length === 0 ? (
                  <p className="text-gray-500 text-center py-8">완료된 일정이 없습니다.</p>
                ) : (
                  pastSchedules.map((schedule) => (
                    <Card key={schedule.id} className="border-l-4 border-l-gray-300 opacity-60">
                      <CardContent className="pt-4">
                        <div className="flex justify-between items-start mb-2">
                          <h3 className="font-medium line-through">{schedule.title}</h3>
                          <Badge className={getCategoryColor(schedule.category)}>
                            {schedule.category}
                          </Badge>
                        </div>
                        <div className="flex items-center gap-4 text-sm text-gray-600">
                          <span className="flex items-center gap-1">
                            <CalendarIcon className="w-4 h-4" />
                            {schedule.startDate} ~ {schedule.endDate}
                          </span>
                        </div>
                      </CardContent>
                    </Card>
                  ))
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}