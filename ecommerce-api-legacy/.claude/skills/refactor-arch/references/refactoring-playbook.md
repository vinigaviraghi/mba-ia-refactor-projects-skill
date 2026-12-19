# Refactoring playbook

Apply only transformations supported by code evidence and preserve the compatibility baseline.

## 1. Settings extraction

```py
# before
app.config['SECRET_KEY'] = 'secret'
# after
app.config['SECRET_KEY'] = os.environ['SECRET_KEY']
```

## 2. Arbitrary SQL removal

```py
# before: db.execute(request.json['sql'])
# after: repository.find_by_id(request.args['id'])
```

## 3. Route/controller split

```js
// before: app.post('/items', async (req, res) => db.run(...))
// after: router.post('/items', controller.create); // controller -> service -> repository
```

## 4. Service extraction

```py
# before: route validates, calculates, saves and sends email
# after: result = order_service.checkout(payload); return jsonify(result), 201
```

## 5. Repository/model extraction

```js
// before: controller.db.all('SELECT ...')
// after: courseRepository.listActive(callback)
```

## 6. Centralized error handling

```py
# before: repeated except Exception: return {'error': str(e)}, 500
# after: @app.errorhandler(Exception); return {'error': 'Internal server error'}, 500
```

## 7. Password hashing upgrade

```py
# before: hashlib.md5(password.encode()).hexdigest()
# after: generate_password_hash(password); check_password_hash(stored, password)
```

## 8. Deprecated ORM API upgrade

```py
# before: User.query.get(user_id)
# after: db.session.get(User, user_id)
```

## 9. N+1 elimination

```py
# before: [serialize(x) for x in Parent.query.all()]  # each serializes children
# after: Parent.query.options(selectinload(Parent.children)).all()
```

## 10. Transactional delete

```js
// before: DELETE user only
// after: transaction(() => { deletePayments(); deleteEnrollments(); deleteUser(); })
```

After each transformation, run syntax/import checks and representative endpoint tests before proceeding.

## 11. Complete route extraction

```py
# before: app.py registers every URL with add_url_rule(...)
# after: app.register_blueprint(api_bp)
# routes/api_routes.py: api_bp.add_url_rule('/items', ..., controller.list_items)
```

Keep `app.py` as the composition root. A route module owns URL-to-controller binding; controllers must not be registered in multiple places.

## 12. Runtime validation and documentation

After user confirmation, install missing dependencies from the existing manifest and run the application or its framework test client against a temporary database. Exercise every method/path in the Phase 1 compatibility baseline, including normal success paths and authorization behavior introduced by the refactor. Prefer the test client when it invokes the real framework application without a TCP listener; it remains valid runtime evidence. If opening a local port is denied, report that infrastructure limitation but continue with the test client instead of leaving endpoint checks unverified. Record the exact commands, status results, and the cleanup of temporary data.

Update the target README with the post-refactoring tree, every environment variable name and safe default, launch instructions, alternate port example and validation commands. Do not write secrets into the README.

## 13. Authentication and authorization boundary

```py
# before: login returns a token string, but routes do not inspect it
return {"token": serializer.dumps({"user_id": user.id})}

# after: protected routes verify an expiring signed token and enforce access
@require_owner_or_role("user_id", "admin")
def update_user(user_id): ...
```

For every authentication finding, trace the credential from issuance to verification. Reject absent, malformed, expired, inactive-user and invalid credentials with `401`; reject authenticated identities without the required role or ownership with `403`. Protect sensitive read and write routes at the route boundary before any controller side effect. Test all three outcomes: no credential, authenticated but unauthorized, and authorized success.
