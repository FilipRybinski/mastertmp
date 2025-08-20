import React from 'react';

interface ComplexElementProps {
  title: string;
  description: string;
  tags: string[];
  animationStyle?: { transform: string; opacity: string };
}

const ComplexElement: React.FC<ComplexElementProps> = ({ title, description, tags, animationStyle }) => {
  return (
    <div 
      className="complex-element"
      style={animationStyle ? { 
        transform: animationStyle.transform, 
        opacity: animationStyle.opacity 
      } : undefined}
    >
      <h4>{title}</h4>
      <p>{description}</p>
      <div className="tags">
        {tags.map((tag, index) => (
          <span key={index} className="tag">{tag}</span>
        ))}
      </div>
    </div>
  );
};

export default ComplexElement; 