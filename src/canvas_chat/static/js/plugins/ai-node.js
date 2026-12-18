/**
 * AI Node Plugin (Built-in)
 *
 * Provides AI response nodes in conversations.
 * AI nodes represent LLM-generated responses in the chat canvas.
 * They support stop/continue controls for streaming responses and include
 * actions for summarizing and creating flashcards. Protocol behavior comes
 * from the shared createNodeProtocolClass factory (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass, STREAMING_RESPONSE_SPEC } from '../node-protocols.js';

/**
 * AINode - Protocol for AI-generated responses
 */
const AINode = createNodeProtocolClass({ label: 'AI', icon: '🤖', ...STREAMING_RESPONSE_SPEC });

NodeRegistry.register({
    type: 'ai',
    protocol: AINode,
    defaultSize: { width: 640, height: 480 },
});

export { AINode };
console.log('AI node plugin loaded');
