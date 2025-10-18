/**
 * Enhanced Card component with multiple variants.
 */
import React from 'react';
import { cn } from '../../lib/utils';
import type { CardProps } from '../../types/api';

const Card: React.FC<CardProps> = ({
  children,
  title,
  className = '',
  variant = 'default',
  ...props
}) => {
  const baseClasses = 'rounded-lg border bg-white shadow-sm';
  
  const variants = {
    default: 'border-gray-200',
    elevated: 'border-gray-200 shadow-lg',
    outlined: 'border-gray-300 shadow-none',
  };

  return (
    <div
      className={cn(baseClasses, variants[variant], className)}
      {...props}
    >
      {title && (
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
        </div>
      )}
      <div className={cn('p-6', title && 'pt-4')}>
        {children}
      </div>
    </div>
  );
};

export default Card;
