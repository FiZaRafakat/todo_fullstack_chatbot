"use client";

import { useSearchParams } from "next/navigation";
import { Suspense } from "react";
import { AuthCard } from "@/components/auth/AuthCard";
import { ResetPasswordForm } from "@/components/auth/ResetPasswordForm";
import { ThemeToggle } from "@/components/theme/ThemeToggle";
import { LoadingSpinner } from "@/components/shared/LoadingSpinner";
import Link from "next/link";
import { Button } from "@/components/ui/button";

function ResetPasswordContent() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token");

  if (!token) {
    return (
      <div className="text-center space-y-4">
        <p className="text-sm text-muted-foreground">
          Invalid or missing reset token. Please request a new password reset.
        </p>
        <Link href="/forgot-password">
          <Button variant="outline">Request New Reset</Button>
        </Link>
      </div>
    );
  }

  return <ResetPasswordForm token={token} />;
}

export default function ResetPasswordPage() {
  return (
    <>
      <div className="fixed top-4 right-4 z-50">
        <ThemeToggle />
      </div>
      <AuthCard title="Set New Password">
        <Suspense fallback={<LoadingSpinner />}>
          <ResetPasswordContent />
        </Suspense>
      </AuthCard>
    </>
  );
}
