"use client";

import { motion } from "framer-motion";
import { Zap, Shield, Sparkles } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

const features = [
  {
    icon: Sparkles,
    title: "Simple",
    description: "Clean, focused interface with no unnecessary complexity. Just you and your tasks.",
  },
  {
    icon: Zap,
    title: "Fast",
    description: "Instant updates, no loading screens. Your tasks sync immediately across devices.",
  },
  {
    icon: Shield,
    title: "Secure",
    description: "Your data is protected with industry-standard encryption. Private and safe.",
  },
];

export function Features() {
  return (
    <section className="py-16 px-4">
      <div className="max-w-5xl mx-auto">
        <div className="grid md:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.4 + index * 0.15, ease: "easeOut" }}
              whileHover={{ y: -8 }}
            >
              <Card className="border-0 shadow-md transition-all hover:shadow-lg glass h-full">
                <CardContent className="pt-6">
                  <div className="rounded-full w-12 h-12 flex items-center justify-center mb-4 bg-primary/10">
                    <feature.icon className="h-6 w-6 text-primary" />
                  </div>
                  <h3 className="text-lg font-semibold mb-2 text-foreground">
                    {feature.title}
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    {feature.description}
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
