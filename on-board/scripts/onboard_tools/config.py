"""Environment configuration for On-board tools.

Purpose:
    Expose credentials without embedding them in tool arguments or declarations.

Copyright:
    Copyright © 2026 Terry Eppler. Distributed under the MIT License.
"""
import os

OPENAI_API_KEY = os.getenv( 'OPENAI_API_KEY', '' )
