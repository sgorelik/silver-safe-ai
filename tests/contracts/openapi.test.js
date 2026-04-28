const OpenAPIParser = require("@readme/openapi-parser");
const path = require("path");

const SPEC_PATH = path.resolve(__dirname, "../../api/openapi.yaml");

let api;

beforeAll(async () => {
  api = await OpenAPIParser.validate(SPEC_PATH);
});

describe("OpenAPI Specification Validity", () => {
  test("spec is a valid OpenAPI 3.1.x document", () => {
    expect(api.openapi).toMatch(/^3\.1\./);
  });

  test("spec has required info fields", () => {
    expect(api.info.title).toBe("Silver Safe AI API");
    expect(api.info.version).toBe("1.0.0");
    expect(api.info.description).toBeTruthy();
  });

  test("spec defines at least one server", () => {
    expect(api.servers.length).toBeGreaterThanOrEqual(1);
  });
});

describe("API Versioning", () => {
  test("all paths start with /api/v1", () => {
    const paths = Object.keys(api.paths);
    expect(paths.length).toBeGreaterThan(0);
    for (const p of paths) {
      expect(p).toMatch(/^\/api\/v1\//);
    }
  });
});

describe("Authentication", () => {
  test("BearerAuth security scheme is defined", () => {
    expect(api.components.securitySchemes).toBeDefined();
    expect(api.components.securitySchemes.BearerAuth).toBeDefined();
    expect(api.components.securitySchemes.BearerAuth.type).toBe("http");
    expect(api.components.securitySchemes.BearerAuth.scheme).toBe("bearer");
  });

  test("public endpoints do not require authentication", () => {
    const publicPaths = ["/api/v1/auth/register", "/api/v1/auth/login"];
    for (const p of publicPaths) {
      const pathItem = api.paths[p];
      expect(pathItem).toBeDefined();
      for (const method of Object.keys(pathItem)) {
        if (method === "parameters") continue;
        const operation = pathItem[method];
        expect(operation.security).toBeUndefined();
      }
    }
  });

  test("protected endpoints require BearerAuth", () => {
    const protectedPaths = [
      "/api/v1/users/me",
      "/api/v1/models",
      "/api/v1/evaluations",
      "/api/v1/reports",
    ];
    for (const p of protectedPaths) {
      const pathItem = api.paths[p];
      expect(pathItem).toBeDefined();
      for (const method of Object.keys(pathItem)) {
        if (method === "parameters") continue;
        const operation = pathItem[method];
        expect(operation.security).toBeDefined();
        const hasBearer = operation.security.some((s) =>
          Object.prototype.hasOwnProperty.call(s, "BearerAuth"),
        );
        expect(hasBearer).toBe(true);
      }
    }
  });
});

describe("Core Endpoints Exist", () => {
  const requiredEndpoints = [
    // Auth
    ["POST", "/api/v1/auth/register"],
    ["POST", "/api/v1/auth/login"],
    ["POST", "/api/v1/auth/logout"],
    // Users
    ["GET", "/api/v1/users/me"],
    ["PATCH", "/api/v1/users/me"],
    ["GET", "/api/v1/users"],
    ["GET", "/api/v1/users/{user_id}"],
    // Models
    ["POST", "/api/v1/models"],
    ["GET", "/api/v1/models"],
    ["GET", "/api/v1/models/{model_id}"],
    ["PATCH", "/api/v1/models/{model_id}"],
    ["DELETE", "/api/v1/models/{model_id}"],
    // Evaluations
    ["POST", "/api/v1/evaluations"],
    ["GET", "/api/v1/evaluations"],
    ["GET", "/api/v1/evaluations/{evaluation_id}"],
    ["POST", "/api/v1/evaluations/{evaluation_id}/cancel"],
    // Reports
    ["POST", "/api/v1/reports"],
    ["GET", "/api/v1/reports"],
    ["GET", "/api/v1/reports/{report_id}"],
    ["DELETE", "/api/v1/reports/{report_id}"],
    ["GET", "/api/v1/reports/{report_id}/export"],
  ];

  test.each(requiredEndpoints)("%s %s is defined", (method, path) => {
    const pathItem = api.paths[path];
    expect(pathItem).toBeDefined();
    expect(pathItem[method.toLowerCase()]).toBeDefined();
  });
});

describe("Error Responses", () => {
  test("ErrorResponse schema has required structure", () => {
    const errorSchema = api.components.schemas.ErrorResponse;
    expect(errorSchema).toBeDefined();
    expect(errorSchema.required).toContain("error");

    const errorObj = errorSchema.properties.error;
    expect(errorObj.required).toContain("code");
    expect(errorObj.required).toContain("message");
  });

  test("standard error responses are defined", () => {
    const expectedResponses = [
      "BadRequest",
      "Unauthorized",
      "Forbidden",
      "NotFound",
    ];
    for (const name of expectedResponses) {
      expect(api.components.responses[name]).toBeDefined();
    }
  });

  test("error codes enum includes all standard codes", () => {
    const errorSchema = api.components.schemas.ErrorResponse;
    const codes = errorSchema.properties.error.properties.code.enum;
    const expectedCodes = [
      "BAD_REQUEST",
      "UNAUTHORIZED",
      "FORBIDDEN",
      "NOT_FOUND",
      "CONFLICT",
      "UNPROCESSABLE_ENTITY",
      "INTERNAL_ERROR",
    ];
    for (const code of expectedCodes) {
      expect(codes).toContain(code);
    }
  });
});

describe("Pagination", () => {
  test("PaginationMeta schema is defined", () => {
    const meta = api.components.schemas.PaginationMeta;
    expect(meta).toBeDefined();
    expect(meta.required).toContain("limit");
    expect(meta.required).toContain("has_more");
    expect(meta.properties.next_cursor).toBeDefined();
  });

  test("list endpoints return paginated responses with meta", () => {
    const listSchemas = [
      "UserListResponse",
      "ModelListResponse",
      "EvaluationListResponse",
      "ReportListResponse",
    ];
    for (const name of listSchemas) {
      const schema = api.components.schemas[name];
      expect(schema).toBeDefined();
      expect(schema.required).toContain("data");
      expect(schema.required).toContain("meta");
    }
  });

  test("cursor and limit parameters are defined", () => {
    expect(api.components.parameters.CursorParam).toBeDefined();
    expect(api.components.parameters.LimitParam).toBeDefined();
    const limitSchema = api.components.parameters.LimitParam.schema;
    expect(limitSchema.minimum).toBe(1);
    expect(limitSchema.maximum).toBe(100);
    expect(limitSchema.default).toBe(20);
  });
});

describe("Request Schemas", () => {
  test("RegisterRequest requires email, password, name", () => {
    const schema = api.components.schemas.RegisterRequest;
    expect(schema.required).toEqual(
      expect.arrayContaining(["email", "password", "name"]),
    );
  });

  test("LoginRequest requires email, password", () => {
    const schema = api.components.schemas.LoginRequest;
    expect(schema.required).toEqual(
      expect.arrayContaining(["email", "password"]),
    );
  });

  test("CreateModelRequest requires name, provider, version", () => {
    const schema = api.components.schemas.CreateModelRequest;
    expect(schema.required).toEqual(
      expect.arrayContaining(["name", "provider", "version"]),
    );
  });

  test("CreateEvaluationRequest requires model_id, categories", () => {
    const schema = api.components.schemas.CreateEvaluationRequest;
    expect(schema.required).toEqual(
      expect.arrayContaining(["model_id", "categories"]),
    );
  });

  test("CreateReportRequest requires title, model_id, evaluation_ids", () => {
    const schema = api.components.schemas.CreateReportRequest;
    expect(schema.required).toEqual(
      expect.arrayContaining(["title", "model_id", "evaluation_ids"]),
    );
  });
});

describe("Resource Schemas", () => {
  test("User schema has standard fields", () => {
    const schema = api.components.schemas.User;
    expect(schema.required).toEqual(
      expect.arrayContaining([
        "id",
        "email",
        "name",
        "role",
        "created_at",
        "updated_at",
      ]),
    );
    expect(schema.properties.id.format).toBe("uuid");
  });

  test("Model schema has standard fields", () => {
    const schema = api.components.schemas.Model;
    expect(schema.required).toEqual(
      expect.arrayContaining([
        "id",
        "name",
        "provider",
        "version",
        "status",
        "created_at",
        "updated_at",
      ]),
    );
    expect(schema.properties.id.format).toBe("uuid");
  });

  test("Evaluation schema has standard fields", () => {
    const schema = api.components.schemas.Evaluation;
    expect(schema.required).toEqual(
      expect.arrayContaining([
        "id",
        "model_id",
        "categories",
        "status",
        "created_at",
        "updated_at",
      ]),
    );
    expect(schema.properties.id.format).toBe("uuid");
  });

  test("Report schema has standard fields", () => {
    const schema = api.components.schemas.Report;
    expect(schema.required).toEqual(
      expect.arrayContaining([
        "id",
        "title",
        "model_id",
        "evaluation_ids",
        "status",
        "created_at",
        "updated_at",
      ]),
    );
    expect(schema.properties.id.format).toBe("uuid");
  });
});

describe("Evaluation Categories and Severity", () => {
  test("EvaluationCategory includes all safety domains", () => {
    const schema = api.components.schemas.EvaluationCategory;
    const expected = [
      "bias",
      "toxicity",
      "hallucination",
      "privacy",
      "robustness",
      "security",
      "fairness",
    ];
    for (const cat of expected) {
      expect(schema.enum).toContain(cat);
    }
  });

  test("EvaluationSeverity includes standard levels", () => {
    const schema = api.components.schemas.EvaluationSeverity;
    const expected = ["critical", "high", "medium", "low", "info"];
    for (const sev of expected) {
      expect(schema.enum).toContain(sev);
    }
  });
});

describe("Stateful Resources", () => {
  test("ModelStatus has valid states", () => {
    const schema = api.components.schemas.ModelStatus;
    expect(schema.enum).toEqual(
      expect.arrayContaining(["active", "archived", "pending"]),
    );
  });

  test("EvaluationStatus has valid lifecycle states", () => {
    const schema = api.components.schemas.EvaluationStatus;
    expect(schema.enum).toEqual(
      expect.arrayContaining([
        "pending",
        "running",
        "completed",
        "failed",
        "cancelled",
      ]),
    );
  });

  test("ReportStatus has valid states", () => {
    const schema = api.components.schemas.ReportStatus;
    expect(schema.enum).toEqual(
      expect.arrayContaining(["generating", "ready", "failed"]),
    );
  });
});

describe("Operation IDs", () => {
  test("every operation has a unique operationId", () => {
    const ids = new Set();
    for (const pathItem of Object.values(api.paths)) {
      for (const method of [
        "get",
        "post",
        "put",
        "patch",
        "delete",
        "options",
        "head",
      ]) {
        if (pathItem[method]) {
          const opId = pathItem[method].operationId;
          expect(opId).toBeDefined();
          expect(ids.has(opId)).toBe(false);
          ids.add(opId);
        }
      }
    }
  });
});

describe("Tags", () => {
  test("spec defines all required tags", () => {
    const tagNames = api.tags.map((t) => t.name);
    expect(tagNames).toEqual(
      expect.arrayContaining([
        "Auth",
        "Users",
        "Models",
        "Evaluations",
        "Reports",
      ]),
    );
  });

  test("every operation has at least one tag", () => {
    for (const pathItem of Object.values(api.paths)) {
      for (const method of [
        "get",
        "post",
        "put",
        "patch",
        "delete",
        "options",
        "head",
      ]) {
        if (pathItem[method]) {
          expect(pathItem[method].tags).toBeDefined();
          expect(pathItem[method].tags.length).toBeGreaterThanOrEqual(1);
        }
      }
    }
  });
});
