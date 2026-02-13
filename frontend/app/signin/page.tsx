"use client";

import { useRouter } from "next/navigation";
import { AuthCard } from "@/components/auth/AuthCard";
import { SignInForm } from "@/components/auth/SignInForm";
import { ThemeToggle } from "@/components/theme/ThemeToggle";

export default function SignInPage() {
  const router = useRouter();

  const handleSuccess = () => {
    router.push("/tasks");
  };

  return (
    <>
      <div className="fixed top-4 right-4 z-50">
        <ThemeToggle />
      </div>
      <AuthCard title="Welcome Back">
        <SignInForm onSuccess={handleSuccess} />
      </AuthCard>
    </>
  );
}
