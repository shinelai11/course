import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Chip,
  LinearProgress,
  Avatar,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Paper,
} from '@mui/material';
import {
  TrendingUp,
  School,
  Psychology,
  Star,
  PlayArrow,
  Assignment,
  Timeline,
  EmojiEvents,
} from '@mui/icons-material';
import { useQuery } from 'react-query';

import { useAuth } from '../../contexts/AuthContext';
import { useLearning } from '../../contexts/LearningContext';
import { api } from '../../services/api';
import LearningRecommendationCard from '../../components/Learning/LearningRecommendationCard';
import ProgressChart from '../../components/Charts/ProgressChart';
import SkillRadarChart from '../../components/Charts/SkillRadarChart';

interface DashboardStats {
  totalStudyTime: number;
  sessionsCompleted: number;
  currentStreak: number;
  averageAccuracy: number;
  skillProgress: {
    vocabulary: number;
    grammar: number;
    reading: number;
    listening: number;
    speaking: number;
    writing: number;
  };
}

interface RecentAchievement {
  id: string;
  title: string;
  description: string;
  date: string;
  type: 'vocabulary' | 'grammar' | 'reading' | 'listening' | 'speaking' | 'writing';
}

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const { currentSession } = useLearning();
  const [stats, setStats] = useState<DashboardStats | null>(null);

  // 获取学习进度数据
  const { data: progressData, isLoading: progressLoading } = useQuery(
    ['progress', user?.id],
    () => api.get(`/analytics/${user?.id}/progress`),
    {
      enabled: !!user?.id,
      refetchInterval: 300000, // 5分钟刷新一次
    }
  );

  // 获取学习推荐
  const { data: recommendations, isLoading: recommendationsLoading } = useQuery(
    ['recommendations', user?.id],
    () => api.post('/learning/recommendations', {
      session_context: {
        user_level: progressData?.data?.skill_progress?.vocabulary || 0.5,
        interests: user?.interests || [],
      },
      preferred_duration: 30,
    }),
    {
      enabled: !!user?.id && !!progressData,
      refetchInterval: 600000, // 10分钟刷新一次
    }
  );

  // 模拟最近成就数据
  const recentAchievements: RecentAchievement[] = [
    {
      id: '1',
      title: '词汇大师',
      description: '完成初级词汇学习模块',
      date: '2024-01-15',
      type: 'vocabulary',
    },
    {
      id: '2',
      title: '语法达人',
      description: '掌握基础语法规则',
      date: '2024-01-14',
      type: 'grammar',
    },
    {
      id: '3',
      title: '阅读能手',
      description: '提高阅读理解能力',
      date: '2024-01-13',
      type: 'reading',
    },
  ];

  // 模拟统计数据
  useEffect(() => {
    if (progressData?.data) {
      setStats({
        totalStudyTime: progressData.data.total_study_time || 0,
        sessionsCompleted: progressData.data.sessions_completed || 0,
        currentStreak: 7,
        averageAccuracy: progressData.data.average_accuracy || 0,
        skillProgress: progressData.data.skill_progress || {
          vocabulary: 0.8,
          grammar: 0.7,
          reading: 0.75,
          listening: 0.6,
          speaking: 0.65,
          writing: 0.7,
        },
      });
    }
  }, [progressData]);

  const getSkillColor = (skill: string) => {
    const colors = {
      vocabulary: '#2196f3',
      grammar: '#ff9800',
      reading: '#4caf50',
      listening: '#9c27b0',
      speaking: '#f44336',
      writing: '#795548',
    };
    return colors[skill as keyof typeof colors] || '#757575';
  };

  const getSkillIcon = (skill: string) => {
    const icons = {
      vocabulary: '📚',
      grammar: '📝',
      reading: '📖',
      listening: '🎧',
      speaking: '🗣️',
      writing: '✍️',
    };
    return icons[skill as keyof typeof icons] || '📚';
  };

  if (progressLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <Typography>加载中...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* 欢迎区域 */}
      <Box mb={4}>
        <Typography variant="h4" gutterBottom>
          欢迎回来，{user?.name || '学习者'}！ 👋
        </Typography>
        <Typography variant="body1" color="text.secondary">
          今天准备好继续你的英语学习之旅了吗？
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* 统计卡片 */}
        <Grid item xs={12} md={8}>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        总学习时间
                      </Typography>
                      <Typography variant="h5">
                        {stats?.totalStudyTime || 0} 分钟
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'primary.main' }}>
                      <Timeline />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        完成会话
                      </Typography>
                      <Typography variant="h5">
                        {stats?.sessionsCompleted || 0}
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'secondary.main' }}>
                      <School />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        连续学习
                      </Typography>
                      <Typography variant="h5">
                        {stats?.currentStreak || 0} 天
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'success.main' }}>
                      <TrendingUp />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box>
                      <Typography color="text.secondary" gutterBottom>
                        平均准确率
                      </Typography>
                      <Typography variant="h5">
                        {Math.round((stats?.averageAccuracy || 0) * 100)}%
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: 'warning.main' }}>
                      <Star />
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Grid>

        {/* 快速操作 */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                快速开始
              </Typography>
              <Box display="flex" flexDirection="column" gap={2}>
                <Button
                  variant="contained"
                  startIcon={<PlayArrow />}
                  fullWidth
                  onClick={() => {/* 开始学习会话 */}}
                >
                  继续学习
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<Assignment />}
                  fullWidth
                  onClick={() => {/* 开始评估 */}}
                >
                  能力评估
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<Psychology />}
                  fullWidth
                  onClick={() => {/* 查看进度 */}}
                >
                  学习进度
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* AI推荐内容 */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
                <Typography variant="h6">
                  🤖 AI智能推荐
                </Typography>
                <Chip label="个性化" color="primary" size="small" />
              </Box>
              
              {recommendationsLoading ? (
                <Box display="flex" justifyContent="center" p={3}>
                  <Typography>正在生成个性化推荐...</Typography>
                </Box>
              ) : recommendations?.data ? (
                <LearningRecommendationCard recommendation={recommendations.data} />
              ) : (
                <Typography color="text.secondary">
                  暂无推荐内容，请先完成一些学习活动。
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* 技能雷达图 */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                技能雷达图
              </Typography>
              <Box height={300}>
                <SkillRadarChart data={stats?.skillProgress} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* 技能进度 */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                技能进度
              </Typography>
              <List>
                {stats?.skillProgress && Object.entries(stats.skillProgress).map(([skill, progress]) => (
                  <React.Fragment key={skill}>
                    <ListItem>
                      <ListItemIcon>
                        <Typography variant="h6">{getSkillIcon(skill)}</Typography>
                      </ListItemIcon>
                      <ListItemText
                        primary={
                          <Box display="flex" justifyContent="space-between" alignItems="center">
                            <Typography variant="body1" sx={{ textTransform: 'capitalize' }}>
                              {skill}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                              {Math.round(progress * 100)}%
                            </Typography>
                          </Box>
                        }
                        secondary={
                          <LinearProgress
                            variant="determinate"
                            value={progress * 100}
                            sx={{
                              mt: 1,
                              height: 8,
                              borderRadius: 4,
                              backgroundColor: 'rgba(0,0,0,0.1)',
                              '& .MuiLinearProgress-bar': {
                                backgroundColor: getSkillColor(skill),
                              },
                            }}
                          />
                        }
                      />
                    </ListItem>
                    <Divider />
                  </React.Fragment>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* 最近成就 */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
                <Typography variant="h6">
                  最近成就
                </Typography>
                <EmojiEvents color="primary" />
              </Box>
              <List>
                {recentAchievements.map((achievement, index) => (
                  <React.Fragment key={achievement.id}>
                    <ListItem>
                      <ListItemIcon>
                        <Avatar sx={{ bgcolor: getSkillColor(achievement.type), width: 32, height: 32 }}>
                          <Typography variant="body2">{getSkillIcon(achievement.type)}</Typography>
                        </Avatar>
                      </ListItemIcon>
                      <ListItemText
                        primary={achievement.title}
                        secondary={
                          <Box>
                            <Typography variant="body2" color="text.secondary">
                              {achievement.description}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {achievement.date}
                            </Typography>
                          </Box>
                        }
                      />
                    </ListItem>
                    {index < recentAchievements.length - 1 && <Divider />}
                  </React.Fragment>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* 学习进度图表 */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                学习进度趋势
              </Typography>
              <Box height={300}>
                <ProgressChart />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;