/**
 * Synthesis Node Plugin (Built-in)
 *
 * Provides synthesis nodes for committee chairman's synthesized answers.
 * Synthesis nodes represent the chairman's synthesized response combining
 * multiple committee member opinions. They support stop/continue controls
 * for streaming responses and include actions for summarizing and creating
 * flashcards. Protocol behavior comes from the shared
 * createNodeProtocolClass factory (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass, STREAMING_RESPONSE_SPEC } from '../node-protocols.js';

/**
 * SynthesisNode - Protocol for chairman's synthesized response
 */
const SynthesisNode = createNodeProtocolClass({
    label: 'Synthesis',
    icon: '⚖️',
    ...STREAMING_RESPONSE_SPEC,
});

NodeRegistry.register({
    type: 'synthesis',
    protocol: SynthesisNode,
    defaultSize: { width: 640, height: 480 },
});

export { SynthesisNode };
console.log('Synthesis node plugin loaded');
