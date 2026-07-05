"""
CEMEX Procurement Management System - Flask Application Factory
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from app.database import db, init_db
from app.config import config
from app.auth.guard import authenticate_request
import os

# The built Carbon React SPA (frontend/dist) is served as static files by
# this same Flask app/container — see frontend/README or PROJECT_CONTEXT.md
# for the build step. This path exists only after `npm run build` has run
# (the multi-stage Dockerfile does this at image build time).
FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'dist'))


def create_app(config_name=None):
    """
    Create and configure the Flask application

    Args:
        config_name: Configuration name (development, production, testing)

    Returns:
        Flask application instance
    """
    # Create Flask app with the built-in static route disabled (static_folder=None).
    # Flask would otherwise auto-register its own '/<path:filename>' rule for
    # static_folder, which collides with the SPA catch-all below (both match
    # the same pattern, and Flask's own registers first — every unmatched path,
    # including valid client-side routes, would 404 there before ever reaching
    # serve_spa). FRONTEND_DIST is served manually via send_from_directory instead.
    app = Flask(__name__, static_folder=None)

    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    # Instantiate the config class and load it
    config_instance = config[config_name]()
    app.config.from_object(config_instance)

    # Initialize extensions
    CORS(app)

    # Initialize database
    init_db(app)

    # Register blueprints
    from app.routes.dashboard import dashboard_bp
    from app.routes.locations import locations_bp
    from app.routes.users import users_bp
    from app.routes.vendors import vendors_bp
    from app.routes.materials import materials_bp
    from app.routes.inventory import inventory_bp
    from app.routes.services import services_bp
    from app.routes.maintenance_orders import maintenance_orders_bp
    from app.routes.purchase_orders import purchase_orders_bp
    from app.routes.purchase_requests import purchase_requests_bp
    from app.routes.vouchers import vouchers_bp
    from app.routes.agreements import agreements_bp
    from app.routes.auth import auth_bp
    from app.routes.apikeys import apikeys_bp

    # dashboard_bp now only owns /api/stats (its Jinja/HTMX pages were
    # retired in favor of the SPA below)
    app.register_blueprint(dashboard_bp)

    # Register API blueprints
    app.register_blueprint(locations_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(vendors_bp)
    app.register_blueprint(materials_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(services_bp)
    app.register_blueprint(maintenance_orders_bp)
    app.register_blueprint(purchase_orders_bp)
    app.register_blueprint(purchase_requests_bp)
    app.register_blueprint(vouchers_bp)
    app.register_blueprint(agreements_bp)

    # Auth: /api/auth/login issues JWTs; /api/apikeys manages service API
    # keys. Neither is mirrored under /api/v2 — login must stay reachable
    # without a token, and apikeys aren't part of "the existing API".
    app.register_blueprint(auth_bp)
    app.register_blueprint(apikeys_bp)

    # /api/v2/* mirrors every existing entity blueprint above behind auth
    # (JWT or API key — see app/auth/guard.py). Each blueprint is registered
    # a second time with an overriding url_prefix and a distinct name, so the
    # exact same view functions serve both the open /api/* routes and the
    # gated /api/v2/* routes — no route logic is duplicated, and the
    # original /api/* routes (used today by mcp_server) are completely
    # unaffected.
    v2_blueprints = [
        (locations_bp, '/locations'),
        (users_bp, '/users'),
        (vendors_bp, '/vendors'),
        (materials_bp, '/materials'),
        (inventory_bp, '/inventory'),
        (services_bp, '/services'),
        (maintenance_orders_bp, '/maintenance-orders'),
        (purchase_orders_bp, '/purchase-orders'),
        (purchase_requests_bp, '/purchase-requests'),
        (vouchers_bp, '/vouchers'),
        (agreements_bp, '/agreements'),
        (dashboard_bp, ''),  # dashboard_bp's own route is the absolute
                             # path '/api/stats', so this mirror lands at
                             # /api/v2/api/stats — still gated, just not
                             # perfectly pretty.
    ]
    for bp, path in v2_blueprints:
        app.register_blueprint(bp, url_prefix=f'/api/v2{path}', name=f'{bp.name}_v2')

    app.before_request(authenticate_request)

    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'CEMEX Procurement System',
            'version': '1.0.0'
        })

    # Serve the Carbon React SPA for every non-API route. Registered last so
    # /api/*, /health, and /assets/* (static_url_path) all resolve to their
    # own routes first; this only catches what's left, including client-side
    # routes like /materials on a hard refresh.
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_spa(path):
        # An unmatched /api/... path is a real 404, not a client-side route.
        if path.startswith('api/'):
            return jsonify({'success': False, 'error': 'Resource not found'}), 404
        full_path = os.path.join(FRONTEND_DIST, path) if path else None
        if full_path and os.path.isfile(full_path):
            return send_from_directory(FRONTEND_DIST, path)
        return send_from_directory(FRONTEND_DIST, 'index.html')

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({
            'success': False,
            'error': 'Resource not found'
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

    return app
