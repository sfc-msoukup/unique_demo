-- =============================================================================
-- Git Integration Setup for unique_demo
-- Target: DEMO_DB.UNQUE
-- Repository: https://github.com/sfc-msoukup/unique_demo.git
-- =============================================================================

USE DATABASE DEMO_DB;
USE SCHEMA UNQUE;

-- -----------------------------------------------------------------------------
-- Step 1: Create a secret to store GitHub personal access token (PAT)
-- Replace '<your_github_pat>' with your actual GitHub PAT.
-- The PAT needs at minimum 'repo' scope for private repos, or 'public_repo' for public.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE SECRET git_secret
  TYPE = PASSWORD
  USERNAME = 'sfc-msoukup'
  PASSWORD = '<your_github_pat>';

-- -----------------------------------------------------------------------------
-- Step 2: Create an API integration for GitHub
-- This tells Snowflake which Git URLs are allowed and which credentials to use.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE API INTEGRATION git_api_integration
  API_PROVIDER = git_https_api
  API_ALLOWED_PREFIXES = ('https://github.com/sfc-msoukup')
  ALLOWED_AUTHENTICATION_SECRETS = (git_secret)
  ENABLED = TRUE;

-- -----------------------------------------------------------------------------
-- Step 3: Create the Git repository object in Snowflake
-- This creates a clone reference to the remote GitHub repo.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE GIT REPOSITORY unique_demo_repo
  API_INTEGRATION = git_api_integration
  GIT_CREDENTIALS = git_secret
  ORIGIN = 'https://github.com/sfc-msoukup/unique_demo.git';

-- -----------------------------------------------------------------------------
-- Step 4: Fetch the latest from the remote repository
-- Run this to sync Snowflake's clone with the latest remote state.
-- -----------------------------------------------------------------------------
ALTER GIT REPOSITORY unique_demo_repo FETCH;

-- -----------------------------------------------------------------------------
-- Verification: List branches and files
-- -----------------------------------------------------------------------------
SHOW GIT BRANCHES IN unique_demo_repo;

-- List files in the main branch
LS @unique_demo_repo/branches/main;
