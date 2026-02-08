import { motion } from 'framer-motion';

export function PageWrapper({ children, className = '' }) {
  return (
    <motion.main
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`mx-auto max-w-7xl px-4 py-6 ${className}`}
    >
      {children}
    </motion.main>
  );
}
