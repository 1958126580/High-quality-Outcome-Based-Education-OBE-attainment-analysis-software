/**
 * Loading Spinner Component.
 *
 * A reusable loading indicator with customizable size.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React from 'react';

interface LoadingSpinnerProps {
  /** Size of the spinner */
  size?: 'sm' | 'md' | 'lg';
  /** Custom class name */
  className?: string;
}

/**
 * Loading spinner component.
 *
 * @example
 * ```tsx
 * <LoadingSpinner size="lg" />
 * ```
 */
const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'md',
  className = '',
}) => {
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  };

  return (
    <div className={`flex items-center justify-center ${className}`}>
      <div
        className={`
          ${sizeClasses[size]}
          border-4 border-primary-200 border-t-primary-600
          rounded-full animate-spin
        `}
      />
    </div>
  );
};

export default LoadingSpinner;
