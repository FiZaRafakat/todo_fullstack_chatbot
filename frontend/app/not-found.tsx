"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { FileQuestion } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center px-4 bg-background">
      <motion.div
        className="text-center"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
      >
        <div className="flex justify-center mb-6">
          <div className="rounded-full p-4 bg-muted/80 backdrop-blur-sm animate-float">
            <FileQuestion className="h-12 w-12 text-muted-foreground" />
          </div>
        </div>

        <h1 className="text-4xl font-bold mb-2 text-foreground">
          404
        </h1>

        <h2 className="text-xl font-medium mb-4 text-foreground">
          Page not found
        </h2>

        <p className="text-sm mb-8 max-w-sm mx-auto text-muted-foreground">
          Sorry, we couldn&apos;t find the page you&apos;re looking for.
          It might have been moved or doesn&apos;t exist.
        </p>

        <Link href="/">
          <Button>Go back home</Button>
        </Link>
      </motion.div>
    </div>
  );
}
