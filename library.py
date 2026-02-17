import io
from flask import Flask, render_template, request, redirect, url_for, send_file,  flash, session
from werkzeug.utils import secure_filename
from flask_sqlalchemy import SQLAlchemy
import qrcode
import os
from datetime import datetime
import socket
import os
import boto3
import base64
import pandas as pd
import io
import time