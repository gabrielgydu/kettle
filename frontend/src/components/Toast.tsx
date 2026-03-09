import { useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";

interface Props {
  message: string | null;
  onClose: () => void;
}

export function Toast({ message, onClose }: Props) {
  useEffect(() => {
    if (!message) return;
    const id = setTimeout(onClose, 3000);
    return () => clearTimeout(id);
  }, [message, onClose]);

  return (
    <AnimatePresence>
      {message && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 20 }}
          transition={{ duration: 0.2 }}
          className="fixed bottom-8 left-1/2 -translate-x-1/2 rounded-xl bg-card border border-border px-5 py-3 text-sm text-text shadow-lg"
        >
          {message}
        </motion.div>
      )}
    </AnimatePresence>
  );
}
