/** Public synthetic test key via the real signer; never a deployed key or JWT. */
import { createProxyContextSigner } from "../../src/proxyContext.mjs";

export function testContextSigner(config) {
  return createProxyContextSigner(config, {
    readKey: () => Uint8Array.from({ length: 32 }, (_, index) => index),
  });
}
