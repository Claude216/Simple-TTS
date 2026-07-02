"""
Document Extraction Module
Uses docx2python to extract text and structure from docx files
"""

from docx2python import docx2python
from typing import Dict, List, Any
import logging

try:
    from .structure_parser import normalize_text
except ImportError:
    from structure_parser import normalize_text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentExtractor:
    """Extract structured content from DOCX files using docx2python"""
    
    def __init__(self, docx_path: str):
        """
        Initialize extractor with docx file path
        
        Args:
            docx_path: Path to the docx file
        """
        self.docx_path = docx_path
        self.doc_result = None
        
    def extract(self) -> Dict[str, Any]:
        """
        Extract document content and structure
        
        Returns:
            Dictionary containing:
                - text: Full document text
                - structure: Structured content
                - metadata: Document metadata
        """
        try:
            logger.info(f"Extracting document: {self.docx_path}")
            self.doc_result = docx2python(self.docx_path)
            
            # Get full text and clean up extraction artifacts (hyphenation
            # breaks, spaced times, media markers, tabs, excess blank lines)
            raw_text = self.doc_result.text
            body_text = normalize_text(raw_text)

            # Get structured content
            document_structure = self.doc_result.document

            extraction_result = {
                'text': body_text,
                'raw_text': raw_text,
                'structure': document_structure,
                'metadata': {
                    'source': self.docx_path,
                    'extraction_method': 'docx2python'
                }
            }
            
            logger.info("Document extraction completed successfully")
            return extraction_result
            
        except Exception as e:
            logger.error(f"Error extracting document: {e}")
            raise
            
    def close(self):
        """Clean up resources"""
        if self.doc_result:
            # docx2python doesn't require explicit cleanup
            self.doc_result = None


def extract_document(docx_path: str) -> Dict[str, Any]:
    """
    Convenience function to extract document content
    
    Args:
        docx_path: Path to the docx file
        
    Returns:
        Dictionary containing extracted content
    """
    extractor = DocumentExtractor(docx_path)
    result = extractor.extract()
    extractor.close()
    return result


if __name__ == "__main__":
    # Test extraction
    import sys
    
    if len(sys.argv) > 1:
        docx_path = sys.argv[1]
    else:
        docx_path = "../listening_problem.docx"
        
    print(f"Extracting: {docx_path}\n")
    
    extractor = DocumentExtractor(docx_path)
    result = extractor.extract()
    
    print("=" * 80)
    print("EXTRACTED TEXT")
    print("=" * 80)
    print(result['text'][:2000])  # Print first 2000 chars
    print("\n...")
    print(f"\nTotal characters: {len(result['text'])}")
    
    extractor.close()
