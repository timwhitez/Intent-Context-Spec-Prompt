# 规范工程 - Schema 定义

## 意图元数据 Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["intent_type", "confidence", "original_request", "core_goal"],
  "properties": {
    "intent_type": {
      "type": "string",
      "enum": ["chat", "query", "code_generation", "code_modification", "debugging", "analysis"]
    },
    "sub_type": {
      "type": "string"
    },
    "confidence": {
      "type": "number",
      "minimum": 0,
      "maximum": 1
    },
    "original_request": {
      "type": "string",
      "minLength": 1,
      "description": "用户原话，必须完整保留"
    },
    "core_goal": {
      "type": "string",
      "minLength": 1
    },
    "success_criteria": {
      "type": "array",
      "items": {"type": "string"},
      "minItems": 1
    },
    "required_tools": {
      "type": "array",
      "items": {"type": "string"}
    },
    "route_to": {
      "type": ["string", "null"]
    }
  }
}
```

## 任务书 Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["id", "status", "created", "intent_type", "sop"],
  "properties": {
    "id": {
      "type": "string",
      "pattern": "^task-\\d{4}-\\d{2}-\\d{2}-\\d{3}$"
    },
    "status": {
      "type": "string",
      "enum": ["pending", "in_progress", "completed", "failed", "needs_revision"]
    },
    "created": {
      "type": "string",
      "format": "date-time"
    },
    "updated": {
      "type": "string",
      "format": "date-time"
    },
    "intent_type": {
      "type": "string"
    },
    "confidence": {
      "type": "number"
    },
    "intent_anchor": {
      "type": "object",
      "required": ["original_request", "core_goal", "success_criteria"],
      "properties": {
        "original_request": {"type": "string"},
        "core_goal": {"type": "string"},
        "success_criteria": {
          "type": "array",
          "items": {"type": "string"}
        }
      }
    },
    "sop": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["step", "description", "status"],
        "properties": {
          "step": {"type": "integer"},
          "description": {"type": "string"},
          "status": {
            "type": "string",
            "enum": ["pending", "in_progress", "completed", "skipped"]
          },
          "completed_at": {"type": "string"},
          "evidence": {"type": "string"}
        }
      }
    }
  }
}
```

## 审核结果 Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["verdict", "intent_alignment", "overall_score"],
  "properties": {
    "verdict": {
      "type": "string",
      "enum": ["pass", "fail", "needs_revision"]
    },
    "intent_alignment": {
      "type": "object",
      "required": ["score", "core_goal_achieved", "success_criteria_check"],
      "properties": {
        "score": {
          "type": "number",
          "minimum": 0,
          "maximum": 100
        },
        "original_intent": {"type": "string"},
        "core_goal_achieved": {"type": "boolean"},
        "success_criteria_check": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "criterion": {"type": "string"},
              "passed": {"type": "boolean"},
              "evidence": {"type": "string"}
            }
          }
        },
        "gaps": {
          "type": "array",
          "items": {"type": "string"}
        }
      }
    },
    "completeness": {
      "type": "object",
      "properties": {
        "score": {"type": "number"},
        "issues": {"type": "array", "items": {"type": "string"}},
        "lazy_patterns_found": {"type": "array", "items": {"type": "string"}}
      }
    },
    "correctness": {
      "type": "object",
      "properties": {
        "score": {"type": "number"},
        "bugs": {"type": "array", "items": {"type": "string"}},
        "syntax_errors": {"type": "array", "items": {"type": "string"}}
      }
    },
    "overall_score": {
      "type": "number",
      "minimum": 0,
      "maximum": 100
    },
    "suggestions": {
      "type": "array",
      "items": {"type": "string"}
    },
    "required_fixes": {
      "type": "array",
      "items": {"type": "string"}
    }
  }
}
```

## 黑板数据 Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "task_id": {"type": ["string", "null"]},
    "updated": {"type": "string", "format": "date-time"},
    "contributors": {
      "type": "array",
      "items": {"type": "string"}
    },
    "intent_layer": {
      "type": "object",
      "description": "来自 intent-router 的输出"
    },
    "context_layer": {
      "type": "object",
      "description": "来自 context-builder 的输出"
    },
    "spec_layer": {
      "type": "object",
      "description": "输出规范定义"
    },
    "pending_queue": {
      "type": "array",
      "items": {"type": "string"}
    },
    "agent_messages": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "from": {"type": "string"},
          "to": {"type": "string"},
          "message": {"type": "string"}
        }
      }
    }
  }
}
```

## 情景记忆 Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["date", "task_id", "outcome", "original_intent", "summary"],
  "properties": {
    "date": {
      "type": "string",
      "format": "date"
    },
    "task_id": {"type": "string"},
    "outcome": {
      "type": "string",
      "enum": ["success", "partial", "failed"]
    },
    "tags": {
      "type": "array",
      "items": {"type": "string"}
    },
    "original_intent": {
      "type": "object",
      "required": ["user_request", "core_goal"],
      "properties": {
        "user_request": {"type": "string"},
        "core_goal": {"type": "string"},
        "success_criteria_achieved": {
          "type": "array",
          "items": {"type": "string"}
        }
      }
    },
    "summary": {"type": "string"},
    "key_decisions": {
      "type": "array",
      "items": {"type": "string"}
    },
    "patterns_learned": {
      "type": "array",
      "items": {"type": "string"}
    },
    "problems_encountered": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "problem": {"type": "string"},
          "solution": {"type": "string"}
        }
      }
    }
  }
}
```
