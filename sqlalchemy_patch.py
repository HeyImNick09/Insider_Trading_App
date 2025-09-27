"""
SQLAlchemy Compatibility Patch

This module provides a patch for SQLAlchemy compatibility issues with Python 3.13.
It should be imported before any SQLAlchemy imports.
"""
import sys
import types
import typing

# Apply patch only if needed
if sys.version_info >= (3, 13):
    # Save original __init_subclass__ method
    original_init_subclass = typing.Generic.__init_subclass__
    
    # Define patched method
    def patched_init_subclass(cls, *args, **kwargs):
        # Skip the check for TypingOnly classes
        if hasattr(cls, '__orig_bases__') and any(
            getattr(base, '__origin__', None) == typing.Generic for base in cls.__orig_bases__
        ):
            # For Generic classes, apply normal initialization
            return original_init_subclass(cls, *args, **kwargs)
        # For other classes, just pass through
        return super(typing.Generic, cls).__init_subclass__(*args, **kwargs)
    
    # Apply the patch
    typing.Generic.__init_subclass__ = patched_init_subclass
    
    print("SQLAlchemy compatibility patch applied for Python 3.13+")
