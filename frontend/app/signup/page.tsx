"use client";

import { useRouter } from "next/navigation";
import { AuthCard } from "@/components/auth/AuthCard";
import { SignUpForm } from "@/components/auth/SignUpForm";
import { ThemeToggle } from "@/components/theme/ThemeToggle";

export default function SignUpPage() {
  const router = useRouter();

  const handleSuccess = () => {
    router.push("/tasks");
  };

  return (
    <>
      <div className="fixed top-4 right-4 z-50">
        <ThemeToggle />
      </div>
      <AuthCard title="Create Account">
        <SignUpForm onSuccess={handleSuccess} />
      </AuthCard>
    </>
  );
}
