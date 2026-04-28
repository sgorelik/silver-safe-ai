#!/usr/bin/env node

/**
 * Validates the OpenAPI specification file.
 * Usage: node scripts/validate-spec.js
 */

const OpenAPIParser = require("@readme/openapi-parser");
const path = require("path");

const SPEC_PATH = path.resolve(__dirname, "../api/openapi.yaml");

async function main() {
  try {
    const api = await OpenAPIParser.validate(SPEC_PATH);
    console.log(
      `OpenAPI spec is valid: ${api.info.title} v${api.info.version}`,
    );
    console.log(`  Paths: ${Object.keys(api.paths).length}`);
    console.log(`  Schemas: ${Object.keys(api.components.schemas).length}`);
    process.exit(0);
  } catch (err) {
    console.error("OpenAPI validation failed:");
    console.error(err.message);
    process.exit(1);
  }
}

main();
