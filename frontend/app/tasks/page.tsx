"use client";

import { useState, useEffect, useMemo } from "react";
import { useRouter } from "next/navigation";
import { useSession, signOut } from "@/lib/auth";
import { apiClient } from "@/lib/api-client";
import type { Task, TaskCreate } from "@/lib/types";
import { Header } from "@/components/tasks/Header";
import { TaskList } from "@/components/tasks/TaskList";
import { TaskForm } from "@/components/tasks/TaskForm";
import { FilterTabs } from "@/components/tasks/FilterTabs";
import { ProgressBar } from "@/components/tasks/ProgressBar";
import { LoadingSpinner } from "@/components/shared/LoadingSpinner";

type FilterTab = "all" | "active" | "completed";

export default function TasksPage() {
  const router = useRouter();
  const { data: session, isPending } = useSession();

  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [activeFilter, setActiveFilter] = useState<FilterTab>("all");

  useEffect(() => {
    if (!isPending && !session) {
      router.push("/signin");
    }
  }, [session, isPending, router]);

  useEffect(() => {
    if (session) {
      fetchTasks();
    }
  }, [session]);

  const fetchTasks = async () => {
    setIsLoading(true);
    try {
      const response = await apiClient.getTasks();
      setTasks(response.tasks);
    } catch (err) {
      console.error("Error fetching tasks:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const filteredTasks = useMemo(() => {
    switch (activeFilter) {
      case "active":
        return tasks.filter((t) => !t.completed);
      case "completed":
        return tasks.filter((t) => t.completed);
      default:
        return tasks;
    }
  }, [tasks, activeFilter]);

  const counts = useMemo(
    () => ({
      all: tasks.length,
      active: tasks.filter((t) => !t.completed).length,
      completed: tasks.filter((t) => t.completed).length,
    }),
    [tasks]
  );

  const handleCreateTask = async (data: TaskCreate) => {
    const newTask = await apiClient.createTask(data);
    setTasks((prev) => [newTask, ...prev]);
  };

  const handleEditTask = async (data: TaskCreate) => {
    if (!editingTask) return;
    const updatedTask = await apiClient.updateTask(editingTask.id, {
      title: data.title,
      description: data.description,
      priority: data.priority,
      due_date: data.due_date,
    });
    setTasks((prev) =>
      prev.map((task) => (task.id === updatedTask.id ? updatedTask : task))
    );
    setEditingTask(null);
  };

  const handleToggle = async (taskId: string, completed: boolean) => {
    setTasks((prev) =>
      prev.map((task) =>
        task.id === taskId ? { ...task, completed } : task
      )
    );
    try {
      await apiClient.updateTask(taskId, { completed });
    } catch (err) {
      setTasks((prev) =>
        prev.map((task) =>
          task.id === taskId ? { ...task, completed: !completed } : task
        )
      );
    }
  };

  const handleDelete = async (taskId: string) => {
    const originalTasks = tasks;
    setTasks((prev) => prev.filter((task) => task.id !== taskId));
    try {
      await apiClient.deleteTask(taskId);
    } catch (err) {
      setTasks(originalTasks);
    }
  };

  const handleLogout = async () => {
    await signOut();
    router.push("/");
  };

  if (isPending) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <LoadingSpinner size="lg" />
          <p className="mt-4 text-sm text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  if (!session) {
    return null;
  }

  return (
    <div className="min-h-screen bg-background">
      <Header onLogout={handleLogout} />

      <main className="max-w-2xl mx-auto px-4 py-8">
        {/* Progress Bar */}
        {tasks.length > 0 && (
          <ProgressBar
            completed={counts.completed}
            total={counts.all}
            className="mb-6"
          />
        )}

        {/* Create/Edit Form */}
        {editingTask ? (
          <TaskForm
            onSubmit={handleEditTask}
            initialTask={editingTask}
            onCancel={() => setEditingTask(null)}
          />
        ) : (
          <TaskForm onSubmit={handleCreateTask} />
        )}

        {/* Filter Tabs */}
        {tasks.length > 0 && (
          <div className="mb-4">
            <FilterTabs
              activeTab={activeFilter}
              onTabChange={setActiveFilter}
              counts={counts}
            />
          </div>
        )}

        {/* Task List */}
        <TaskList
          tasks={filteredTasks}
          loading={isLoading}
          onToggle={handleToggle}
          onEdit={setEditingTask}
          onDelete={handleDelete}
          onCreate={() => setEditingTask(null)}
        />
      </main>
    </div>
  );
}
