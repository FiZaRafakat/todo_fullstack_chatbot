"use client";

import { motion } from "framer-motion";
import { CheckCircle2 } from "lucide-react";

export function Hero() {
  return (
    <section className="py-20 px-4 text-center">
      <div className="max-w-3xl mx-auto">
        <motion.div
          className="mb-6 flex justify-center"
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
        >
          <div className="rounded-full p-3 bg-primary/10 animate-float">
            <CheckCircle2 className="h-12 w-12 text-primary" />
          </div>
        </motion.div>

        <motion.h1
          className="text-4xl md:text-5xl font-bold tracking-tight mb-4 text-foreground"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1, ease: "easeOut" }}
        >
          Organize your tasks,
          <br />
          <span className="gradient-text">simplify your life</span>
        </motion.h1>

        <motion.p
          className="text-lg md:text-xl max-w-2xl mx-auto text-muted-foreground"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2, ease: "easeOut" }}
        >
          A creative AI workspace that helps you stay on top of your work.
          No clutter, no distractions &mdash; just your tasks and the clarity to complete them.
        </motion.p>
      </div>
    </section>
  );
}
