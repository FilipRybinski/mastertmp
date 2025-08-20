import React from 'react';

interface SimpleElementProps {
  text: string;
  animationStyle?: string;
}

const SimpleElement: React.FC<SimpleElementProps> = ({ text, animationStyle }) => {
  return (
    <div 
      className="simple-element"
      style={animationStyle ? { transform: animationStyle } : undefined}
    >
      {text}
    </div>
  );
};

export default SimpleElement; 