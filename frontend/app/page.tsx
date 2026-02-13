"use client";

import { motion } from "framer-motion";
import { Hero } from "@/components/landing/Hero";
import { Features } from "@/components/landing/Features";
import { CTAButtons } from "@/components/landing/CTAButtons";
import { ThemeToggle } from "@/components/theme/ThemeToggle";

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-background">
      {/* Theme Toggle in top-right */}
      <div className="fixed top-4 right-4 z-50">
        <ThemeToggle />
      </div>

      {/* Hero Section */}
      <Hero />

      {/* CTA Buttons */}
      <CTAButtons />

      {/* Features Section */}
      <Features />

      {/* Footer */}
      <motion.footer
        className="py-8 px-4 text-center"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.6 }}
      >
        <p className="text-sm text-muted-foreground">
          Built with care for your productivity.
        </p>
      </motion.footer>
    </main>
  );
}
