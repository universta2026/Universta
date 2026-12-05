-- Universities load as 'draft' (the website shows only 'published' ones). Run the part you want.
-- Check first:  SELECT status, needs_verification, count(*) FROM universities GROUP BY 1, 2;

-- 1) Publish every verified university ("Institutions by City" sheet):
UPDATE universities SET status = 'published' WHERE needs_verification = false AND status = 'draft';

-- 2) Also publish the "Needs Verification" ones (the page then shows a "being verified" note):
-- UPDATE universities SET status = 'published' WHERE needs_verification = true AND status = 'draft';
